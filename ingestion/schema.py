import re
from datetime import datetime

REQUIRED_THREAD_KEYS = {
    "thread_id", "subject", "participants", "messages", 
    "summary", "importance", "importance_reason", 
    "tasks", "draft_reply"
}

REQUIRED_MESSAGE_KEYS = {"from", "date", "body"}
REQUIRED_TASK_KEYS = {"description", "deadline"}

def validate_iso_date(value):
    if value is None:
        return
    try:
        # replace Z with +00:00 for strict datetime parsing in python
        datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        raise AssertionError(f"Invalid ISO date format: {value}")

def validate_email_format(value):
    # Permissive check for bare email: something@something.tld
    if not re.match(r"^[^@\s<>]+@[^@\s<>]+\.[^@\s<>]+$", value):
        raise AssertionError(f"Participant must be a bare email address, got: {value}")

def validate_schema(thread):
    """
    Validates a single thread against the Phase 0 contract schema.
    """
    if not isinstance(thread, dict):
        raise AssertionError("Thread must be a dictionary")
        
    missing_keys = REQUIRED_THREAD_KEYS - thread.keys()
    if missing_keys:
        raise AssertionError(f"Thread missing required keys: {missing_keys}")
        
    assert isinstance(thread["thread_id"], str), "thread_id must be a string"
    assert isinstance(thread["subject"], str), "subject must be a string"
    assert isinstance(thread["participants"], list), "participants must be a list"
    
    for p in thread["participants"]:
        assert isinstance(p, str), "participant must be a string"
        validate_email_format(p)
    
    assert isinstance(thread["messages"], list), "messages must be a list"
    for msg in thread["messages"]:
        if not isinstance(msg, dict):
            raise AssertionError("Message must be a dictionary")
        msg_missing = REQUIRED_MESSAGE_KEYS - msg.keys()
        if msg_missing:
            raise AssertionError(f"Message missing required keys: {msg_missing}")
            
        assert isinstance(msg["from"], str), "message from must be a string"
        assert isinstance(msg["date"], str), "message date must be a string"
        assert isinstance(msg["body"], str), "message body must be a string"
        validate_iso_date(msg["date"])
        
    summary = thread["summary"]
    assert summary is None or isinstance(summary, str), "summary must be string or null"
    
    importance = thread["importance"]
    assert importance in (None, "high", "medium", "low"), "importance must be high, medium, low, or null"
    
    importance_reason = thread["importance_reason"]
    assert importance_reason is None or isinstance(importance_reason, str), "importance_reason must be string or null"
    
    tasks = thread["tasks"]
    assert isinstance(tasks, list), "tasks must be a list"
    for task in tasks:
        if not isinstance(task, dict):
            raise AssertionError("Task must be a dictionary")
        task_missing = REQUIRED_TASK_KEYS - task.keys()
        if task_missing:
            raise AssertionError(f"Task missing required keys: {task_missing}")
            
        assert isinstance(task["description"], str), "task description must be a string"
        deadline = task["deadline"]
        assert deadline is None or isinstance(deadline, str), "task deadline must be string or null"
        validate_iso_date(deadline)
        
    draft_reply = thread["draft_reply"]
    assert draft_reply is None or isinstance(draft_reply, str), "draft_reply must be string or null"
