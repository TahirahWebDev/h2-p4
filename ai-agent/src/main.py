import asyncio
from fastapi import FastAPI
import logging
from sqlmodel import SQLModel, select
from database import SessionLocal
from config import config

app = FastAPI(title="AI Agent Service", version="0.1.0")

@app.get("/")
def read_root():
    return {"message": "AI Agent Service API"}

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
        with SessionLocal() as session:
            # Perform a simple query to test DB connectivity
            # Using a placeholder model - adjust based on actual models
            result = session.exec(select(SQLModel).limit(1)).first()

        return {"status": "ready"}
    except Exception as e:
        logging.error(f"Readiness check failed: {str(e)}")
        return {"status": "not_ready", "reason": str(e)}, 503

@app.on_event("shutdown")
def on_shutdown():
    """Graceful shutdown handler"""
    logging.info("AI Agent Service shutting down gracefully...")
    # Add any cleanup code here if needed

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)