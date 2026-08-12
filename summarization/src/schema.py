"""
Shared thread schema — mirrors shared/schema.md.
Keep this in sync with P1 (ingestion) if the schema changes.
"""
from typing import List, Optional
from pydantic import BaseModel


class Message(BaseModel):
    message_id: str
    sender: str
    sender_email: Optional[str] = None
    recipients: List[str] = []
    timestamp: str
    subject: str
    body: str
    snippet: Optional[str] = None


class Thread(BaseModel):
    thread_id: str
    subject: str
    participants: List[str] = []
    last_updated: Optional[str] = None
    messages: List[Message] = []


class ImportanceResult(BaseModel):
    importance: str  # "high" | "medium" | "low"
    reason: str
