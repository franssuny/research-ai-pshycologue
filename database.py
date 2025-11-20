# database.py
import os
import uuid
from datetime import datetime

from dotenv import load_dotenv
from sqlalchemy import (
    create_engine, Column, String, Text, DateTime,
    ForeignKey, BigInteger
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

load_dotenv()

# Example:
# postgresql://postgres:password@host:5432/postgres
DATABASE_URL = os.getenv("SUPABASE_DB_URL")

# SQLAlchemy Sync Engine (recommended for psycopg2)
engine = create_engine(DATABASE_URL, echo=False)

# DB Session
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


# -------------------------------------------------------------------------
# MODELS
# -------------------------------------------------------------------------
class Session(Base):
    __tablename__ = "sessions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)

    messages = relationship(
        "Message",
        back_populates="session",
        cascade="all, delete-orphan"
    )


class Message(Base):
    __tablename__ = "messages"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    session_id = Column(UUID(as_uuid=True), ForeignKey("sessions.id"), nullable=False)
    role = Column(String, nullable=False)      # user / assistant
    agent = Column(String, nullable=True)      # nama agent crew
    content = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)

    session = relationship("Session", back_populates="messages")


# -------------------------------------------------------------------------
# DEPENDENCY (dipakai di FastAPI)
# -------------------------------------------------------------------------
def get_db():
    """Dipakai di FastAPI route"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# -------------------------------------------------------------------------
# INITIALIZER
# -------------------------------------------------------------------------
def init_db():
    """Create tables (jalankan sekali)"""
    Base.metadata.create_all(bind=engine)