# Summarization / Importance Service (P2)

Two pure functions used by the AI Email Assistant:

- `summarize_thread(thread: dict) -> str` — 2-3 sentence summary
- `score_importance(thread: dict) -> dict` — `{"importance": "high"|"medium"|"low", "reason": str}`

No UI, no direct DB/API server here — this is a library module + CLI verify
script, consumed later by P5's backend. Reads only from
`shared/mock-data/threads.json`.

## Setup

```bash
# from inside summarization/
python -m venv venv

# activate:
source venv/bin/activate        # macOS/Linux
venv\Scripts\activate           # Windows

pip install -r requirements.txt

cp .env.example .env
# then edit .env and paste your real OPENAI_API_KEY
```

## Run (verify step)

```bash
python -m src.main
```

Expected: prints subject, summary, and importance label for 3 sample
threads from `shared/mock-data/threads.json`. Sample mock data is
included so you can develop against it before P1 delivers real
`threads.json` — just drop their file into the same path when it's ready
(same schema, so nothing else changes).

## Tests (no API key required)

```bash
pytest tests/
```

## Folder boundaries

- Reads: `shared/mock-data/threads.json`
- Writes: nothing (pure functions, printed output only in `main.py`)
- Does NOT touch `/frontend` or `/backend`

## Schema

See `shared/schema.md`. If P1 changes the thread schema, update
`src/schema.py` and `_thread_to_text()` in `src/summarizer.py` to match.
