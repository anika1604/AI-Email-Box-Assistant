"""
Shared thread schema — matches the team's finalized contract exactly.

{
  "thread_id": "string",
  "subject": "string",
  "participants": ["email"],
  "messages": [{"from": "", "date": "", "body": ""}],
  "summary": "string | null",
  "importance": "high | medium | low | null",
  "importance_reason": "string | null",
  "tasks": [{"description": "", "deadline": "ISO date | null"}],
  "draft_reply": "string | null"
}

Note: summary/importance/importance_reason are fields P2 (this service) fills
in. tasks/draft_reply are P3's fields. They arrive as null in raw ingestion
output — P5 is expected to write our results back into these same keys
rather than nesting them elsewhere.
"""
from typing import List, Optional
from pydantic import BaseModel, Field


class Message(BaseModel):
    from_: str = Field(alias="from")  # "from" is a Python keyword, hence the alias
    date: str
    body: str

    class Config:
        populate_by_name = True


class Task(BaseModel):
    description: str
    deadline: Optional[str] = None  # ISO date, or null


class Thread(BaseModel):
    thread_id: str
    subject: str
    participants: List[str] = []
    messages: List[Message] = []
    summary: Optional[str] = None
    importance: Optional[str] = None  # "high" | "medium" | "low" | None
    importance_reason: Optional[str] = None
    tasks: List[Task] = []
    draft_reply: Optional[str] = None


class ImportanceResult(BaseModel):
    importance: str  # "high" | "medium" | "low"
    reason: str