# AI-Email-Box-Assistant
## Email AI Backend — P5: Backend API + Infra

FastAPI backend serving email thread data for the AI email assistant hackathon.
Backs the shared email thread schema with mock JSON, structured for trivial swap-in of real DB/pipeline calls.

---

## Project Structure

```
hackathon_2/
├── app/
│   ├── main.py          # FastAPI app, CORS, lifespan
│   ├── config.py        # pydantic-settings (.env handling)
│   ├── models.py        # Pydantic schemas (shared contract)
│   ├── routers/
│   │   └── threads.py   # GET /threads, GET /threads/:id, POST /threads/:id/draft
│   └── data/
│       └── store.py     # In-memory store — SWAP POINT for real DB
├── mock_data/
│   └── threads.json     # 5 realistic mock threads (shared with all teams)
├── .env.example         # Document all env vars
├── Dockerfile           # Multi-stage, non-root runtime
├── render.yaml          # One-click Render.com deploy
└── requirements.txt
```

---

## Quickstart (local)

```bash
# 1. Clone and enter the repo
cd hackathon_2

# 2. Create a virtual environment
python -m venv .venv
.venv\Scripts\activate       # Windows
# source .venv/bin/activate  # macOS/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Copy env file
cp .env.example .env         # Edit if needed

# 5. Run the dev server
uvicorn app.main:app --reload
```

Server starts at **http://localhost:8000**. Interactive docs at **http://localhost:8000/docs**.

---

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/` | Health check |
| `GET` | `/threads` | List all email threads |
| `GET` | `/threads/{id}` | Get single thread by ID |
| `POST` | `/threads/{id}/draft` | Update `draft_reply` on a thread |

### Verify with curl

```bash
# List all threads
curl http://localhost:8000/threads | python -m json.tool

# Get a single thread
curl http://localhost:8000/threads/thread_001

# Update draft reply
curl -s -X POST http://localhost:8000/threads/thread_001/draft \
  -H "Content-Type: application/json" \
  -d '{"draft_reply": "Hi team, following up on this."}' | python -m json.tool
```

---

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `HOST` | `0.0.0.0` | Bind address |
| `PORT` | `8000` | Port |
| `ALLOWED_ORIGINS` | `http://localhost:3000,http://localhost:5173` | CORS origins (comma-separated) |
| `APP_ENV` | `development` | `development` or `production` |

---

## Swapping to a Real Database

All data access is isolated in [`app/data/store.py`](app/data/store.py).
Replace the bodies of `get_all()`, `get_by_id()`, and `update_draft()` with your DB calls.
**Zero router changes required.**

---

## Docker

```bash
# Build
docker build -t email-ai-backend .

# Run
docker run -p 8000:8000 --env-file .env email-ai-backend
```

---

## Deploy to Render

1. Push this repo to GitHub.
2. Go to [Render Dashboard](https://dashboard.render.com) → **New → Blueprint**.
3. Connect your repo — Render auto-detects `render.yaml`.
4. Set `ALLOWED_ORIGINS` to your deployed frontend URL in the Render env vars.
