import os
import json
import uuid
from typing import Optional, Dict, Any
from openai import OpenAI
from sqlmodel import Session
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import the TodoTools directly as fallback
from ..tools.todo_tools import TodoTools
from .context7_service import context7_service

class AgentService:
    def __init__(self, session: Session):
        self.session = session

        # Fetch environment variables
        openrouter_key = os.getenv("OPENROUTER_API_KEY")
        openai_key = os.getenv("OPENAI_API_KEY")

        # Determine which API to use based on available keys
        if openrouter_key:
            # Use OpenRouter with required headers for better compatibility
            self.client = OpenAI(
                api_key=openrouter_key,
                base_url="https://openrouter.ai/api/v1",
                default_headers={
                    "HTTP-Referer": "http://localhost:3000", # Helps prevent 401 on some models
                    "X-Title": "Todo App Hackathon",
                }
            )
            self.model = os.getenv("OPENROUTER_MODEL", "openai/gpt-3.5-turbo")
            logger.info(f"AgentService initialized with OpenRouter using model: {self.model}")
            
        elif openai_key:
            # Fallback to OpenAI
            self.client = OpenAI(api_key=openai_key)
            self.model = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
            logger.info(f"AgentService initialized with OpenAI using model: {self.model}")
            
        else:
            # Default to OpenRouter with a placeholder to prevent initialization crash
            self.client = OpenAI(
                api_key="sk-or-v1-placeholder-key-for-initialization",
                base_url="https://openrouter.ai/api/v1"
            )
            self.model = "openai/gpt-3.5-turbo"
            logger.warning("AgentService initialized without API keys. Requests will fail.")

    async def process_user_message(self, user_id: str, message: str, conversation_id: Optional[str] = None) -> Dict[str, Any]:
        # Define the tools that are available to the AI
        available_tools = [
            {
                "type": "function",
                "function": {
                    "name": "add_task",
                    "description": "Create a new task for a user",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "title": {"type": "string", "description": "The task title"},
                            "description": {"type": "string", "description": "The task description"}
                        },
                        "required": ["title"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "list_tasks",
                    "description": "Retrieve tasks from the list",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "status": {"type": "string", "description": "Filter by status: all, pending, or completed"}
                        }
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "delete_task",
                    "description": "Remove a task from the list.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "task_id": {"type": "string", "description": "The task ID to delete."}
                        },
                        "required": ["task_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "update_task",
                    "description": "Update a task for a user",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "task_id": {"type": "string", "description": "The task ID to update"},
                            "title": {"type": "string", "description": "The new title (optional)"},
                            "description": {"type": "string", "description": "The new description (optional)"},
                            "completed": {"type": "boolean", "description": "The new completion status (optional)"}
                        },
                        "required": ["task_id"]
                    }
                }
            }
        ]

        # Add Context7 tools if the user is asking for help/documentation
        message_lower = message.lower()
        if any(keyword in message_lower for keyword in ["documentation", "library", "api", "how to", "help with", "learn about"]):
            available_tools.extend([
                {
                    "type": "function",
                    "function": {
                        "name": "search_documentation",
                        "description": "Search documentation using Context7 API",
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "query": {"type": "string", "description": "The search query"}
                            },
                            "required": ["query"]
                        }
                    }
                }
            ])

        try:
            # Initial call to the AI with tool definitions
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant for a Todo app. You can manage tasks and search technical documentation via Context7 API."},
                    {"role": "user", "content": message}
                ],
                tools=available_tools,
                tool_choice="auto"
            )

            # Handle tool calls if the AI decides to use one
            tool_calls = response.choices[0].message.tool_calls
            if tool_calls:
                tool_results = []
                todo_tools = TodoTools(self.session)

                for tool_call in tool_calls:
                    function_name = tool_call.function.name
                    function_args = json.loads(tool_call.function.arguments)

                    try:
                        if function_name == "add_task":
                            result = todo_tools.create_todo(
                                user_id=user_id,
                                title=function_args.get("title"),
                                description=function_args.get("description")
                            )
                        elif function_name == "list_tasks":
                            status = function_args.get("status", "all")
                            todos = todo_tools.get_todos(user_id=user_id)
                            if status == "pending":
                                todos = [t for t in todos if not t.get("completed", False)]
                            elif status == "completed":
                                todos = [t for t in todos if t.get("completed", False)]
                            result = todos
                        elif function_name == "delete_task":
                            result = todo_tools.delete_todo(
                                todo_id=function_args.get("task_id"),
                                user_id=user_id
                            )
                        elif function_name == "update_task":
                            update_data = {k: v for k, v in function_args.items() if k != "task_id"}
                            result = todo_tools.update_todo(
                                todo_id=function_args.get("task_id"),
                                user_id=user_id,
                                **update_data
                            )
                        elif function_name == "search_documentation":
                            result = await context7_service.search_documentation(
                                query=function_args.get("query", "")
                            )
                        else:
                            result = {"error": f"Unknown function: {function_name}"}
                    except Exception as tool_error:
                        logger.error(f"Error in {function_name}: {str(tool_error)}")
                        result = {"error": str(tool_error)}

                    tool_results.append({
                        "tool_call_id": tool_call.id,
                        "role": "tool",
                        "name": function_name,
                        "content": json.dumps(result)
                    })

                # Follow-up call to summarize results for the user
                final_messages = [
                    {"role": "user", "content": message},
                    response.choices[0].message
                ]
                final_messages.extend(tool_results)

                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=final_messages
                )

            final_message = response.choices[0].message.content or "I have processed your request."
            return {
                "response": final_message,
                "conversation_id": conversation_id or str(uuid.uuid4()),
                "user_id": user_id
            }

        except Exception as e:
            logger.error(f"Error in process_user_message: {str(e)}")
            return {
                "error": str(e),
                "response": "I encountered an error while processing your request.",
                "conversation_id": conversation_id or str(uuid.uuid4()),
                "user_id": user_id
            }