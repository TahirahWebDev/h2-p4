# Session management using external database
# This is a placeholder implementation for external session management

from typing import Optional
from datetime import datetime, timedelta
from sqlmodel import Field, SQLModel, Session, select
import secrets

class SessionModel(SQLModel, table=True):
    id: str = Field(primary_key=True)
    user_id: int
    expires_at: datetime
    created_at: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = True

def create_session(user_id: int, db_session: Session, expiry_minutes: int = 30) -> str:
    """Create a new session in the database"""
    session_id = secrets.token_urlsafe(32)
    expires_at = datetime.utcnow() + timedelta(minutes=expiry_minutes)
    
    session = SessionModel(
        id=session_id,
        user_id=user_id,
        expires_at=expires_at
    )
    
    db_session.add(session)
    db_session.commit()
    
    return session_id

def get_session(session_id: str, db_session: Session) -> Optional[SessionModel]:
    """Retrieve a session from the database"""
    statement = select(SessionModel).where(
        SessionModel.id == session_id,
        SessionModel.is_active == True,
        SessionModel.expires_at > datetime.utcnow()
    )
    session = db_session.exec(statement).first()
    return session

def invalidate_session(session_id: str, db_session: Session) -> bool:
    """Invalidate a session in the database"""
    statement = select(SessionModel).where(SessionModel.id == session_id)
    session = db_session.exec(statement).first()
    
    if session:
        session.is_active = False
        db_session.add(session)
        db_session.commit()
        return True
    
    return False