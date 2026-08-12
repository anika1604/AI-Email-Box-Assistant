"""
Quick demo: shows exactly what extract_tasks() and draft_reply() receive and return.
Run: python demo.py
"""
import json, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from pipeline import extract_tasks, draft_reply

# ── INPUT ─────────────────────────────────────────────────────────────────────
thread = {
    "thread_id": "demo-001",
    "subject": "Website Redesign – Next Steps",
    "participants": ["alice@acme.com", "bob@acme.com"],
    "messages": [
        {
            "from": "alice@acme.com",
            "date": "2026-08-12T08:00:00Z",
            "body": (
                "Hi Bob,\n\n"
                "Following our call, here's what we need:\n"
                "1. Please send me the updated wireframes by August 18th.\n"
                "2. Book a review meeting with the design team before August 20th.\n"
                "3. Share the brand guidelines doc when you get a chance.\n\n"
                "Thanks,\nAlice"
            )
        }
    ],
    "summary": None,
    "importance": None,
    "importance_reason": None,
    "tasks": [],
    "draft_reply": None
}

print("=" * 60)
print("INPUT THREAD")
print("=" * 60)
print(json.dumps(thread, indent=2))

print("\n" + "=" * 60)
print("extract_tasks() OUTPUT")
print("=" * 60)
tasks = extract_tasks(thread)
print(json.dumps(tasks, indent=2))

print("\n" + "=" * 60)
print("draft_reply() OUTPUT")
print("=" * 60)
draft = draft_reply(thread)
print(draft)
