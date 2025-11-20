# schemas.py
from typing import Optional
from uuid import UUID
from pydantic import BaseModel


class ChatRequest(BaseModel):
    session_id: Optional[UUID] = None
    user_id: Optional[str] = None
    message: str


class ChatResponse(BaseModel):
    session_id: UUID
    reply: str