# Use official Python runtime as a parent image
FROM python:3.11-slim

# Set the working directory in the container
WORKDIR /app

# Install dependencies
RUN pip install fastapi uvicorn python-multipart python-dotenv

# Copy the application
COPY . .

# Make port available to the world outside this container
EXPOSE 8002

# Define environment variable
ENV PYTHONPATH=/app

# Run the application
CMD ["python", "-m", "src.main"]