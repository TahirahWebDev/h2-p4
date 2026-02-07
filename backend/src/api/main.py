from fastapi import FastAPI, Request
import traceback
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from .auth import router as auth_router
from .todos import router as todos_router
from .chat_endpoint import router as chat_router
from ..models.user import User
from ..models.todo import Todo
from sqlmodel import SQLModel
from ..database import engine, get_session
from sqlmodel import Session, select
import logging
from ..config import config

app = FastAPI(title="Todo API", version="0.1.0", redirect_slashes=False)

# Configure CORS based on environment
if config.ENVIRONMENT == "development":
    origins = [
        "http://localhost:3000",
        "http://localhost:3001",
        "http://localhost:8000",
    ]
else:
    origins = [
        config.FRONTEND_BASE_URL,
    ]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# Include routers
app.include_router(auth_router, prefix="/api/auth", tags=["auth"])
app.include_router(todos_router, prefix="/api/todos", tags=["todos"])
app.include_router(chat_router, prefix="/api/v1", tags=["chat"])

def create_db_and_tables():
    # Create all tables based on models
    SQLModel.metadata.create_all(engine)

@app.on_event("startup")
def on_startup():
    create_db_and_tables()

@app.get("/")
def read_root():
    return {"message": "Welcome to the Todo API"}

@app.get("/healthz")
def health_check():
    """Health check endpoint for Kubernetes liveness probe"""
    return {"status": "healthy"}

@app.get("/ready")
def readiness_check():
    """Readiness check endpoint for Kubernetes readiness probe"""
    # Check database connectivity
    try:
        # Attempt a simple database query
        from ..database import engine

        with Session(engine) as session:
            # Perform a simple query to test DB connectivity
            result = session.exec(select(User).limit(1)).first()

        return {"status": "ready"}
    except Exception as e:
        logging.error(f"Readiness check failed: {str(e)}")
        return {"status": "not_ready", "reason": str(e)}, 503

@app.on_event("shutdown")
def on_shutdown():
    """Graceful shutdown handler"""
    logging.info("Shutting down gracefully...")
    # Add any cleanup code here if needed

@app.exception_handler(Exception)
async def debug_exception_handler(request: Request, exc: Exception):
    # This will print the exact line causing the crash in your terminal
    print("".join(traceback.format_exception(type(exc), exc, exc.__traceback__)))
    return JSONResponse(
        status_code=500,
        content={"detail": str(exc), "type": str(type(exc))}
    )