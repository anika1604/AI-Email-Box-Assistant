# Shared Thread Schema

This is the contract every microservice reads/writes against.
**P1 must confirm/adjust this** since they own ingestion — but this is the
schema P2's code below assumes, so lock it in with the team ASAP.

```json
{
  "thread_id": "string",
  "subject": "string",
  "participants": ["string (email)"],
  "last_updated": "ISO 8601 timestamp",
  "messages": [
    {
      "message_id": "string",
      "sender": "string (display name)",
      "sender_email": "string",
      "recipients": ["string (email)"],
      "timestamp": "ISO 8601 timestamp",
      "subject": "string",
      "body": "string (plain text)",
      "snippet": "string (short preview, optional)"
    }
  ]
}
```

Top-level `threads.json` produced by P1 is either:
- a raw JSON array of Thread objects, OR
- `{ "threads": [ ...Thread objects... ] }`

Both are handled by the loader in `summarization/src/main.py`.

## P2 output contract (what this service adds)

`summarize_thread(thread) -> str`
2-3 sentence plain-text summary.

`score_importance(thread) -> dict`
```json
{ "importance": "high" | "medium" | "low", "reason": "one sentence" }
```

P5 (backend) should expect these two fields to be merged into the thread
object it serves at `GET /threads` and `GET /threads/:id`, e.g.:

```json
{
  "thread_id": "...",
  "subject": "...",
  "summary": "...",
  "importance": "high",
  "importance_reason": "...",
  ...
}
```
