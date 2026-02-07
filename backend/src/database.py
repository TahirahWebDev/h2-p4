from sqlmodel import create_engine
from typing import Generator
from .config import get_settings
from sqlmodel import Session

# Get database URL from settings
settings = get_settings()
DATABASE_URL = settings.DATABASE_URL

# Create the engine
engine = create_engine(DATABASE_URL, echo=True)


def create_db_and_tables():
    """Create database tables"""
    from .models.base import BaseSQLModel
    BaseSQLModel.metadata.create_all(engine)


def get_session() -> Generator[Session, None, None]:
    """Get database session"""
    with Session(engine) as session:
        yield session


# Define SessionLocal for compatibility with existing code
SessionLocal = Session