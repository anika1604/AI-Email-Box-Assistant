# AI Email Box Assistant 🚀

An end-to-end intelligent inbox assistant built for hackathons. Automatically ingests email threads, summarizes conversations with agentic self-critique, scores importance with tool-use agents, extracts actionable tasks & ISO deadlines, generates professional draft replies, scrubs sensitive PII, and serves everything via a sleek React dashboard.

---

## Architecture Overview

```
AI-Email-Box-Assistant/
├── frontend/               # React + Vite dashboard UI (port 5173)
├── backend/                # FastAPI REST backend & in-memory store (port 8000)
│   ├── app/
│   │   ├── routers/        # threads, ai_router, security_router
│   │   └── security/       # security audit logger
│   └── mock_data/          # 6 canonical test threads (including PII test thread)
├── tasks/                  # Task/deadline extraction + PII Sanitizer & Redactor
├── summarization/          # Agentic summarization + Importance scoring
└── ingestion/              # Gmail API ingestion & token security (AES-256)
```

---

## 🚀 Quick Start (Local Reproduction Guide)

### Prerequisites
- **Python 3.10+**
- **Node.js 18+ & npm**
- **OpenAI API Key**

---

### Step 1: Clone & Configure Environment

```bash
git clone https://github.com/anika1604/AI-Email-Box-Assistant.git
cd AI-Email-Box-Assistant

# Create backend .env from template
cp backend/.env.example backend/.env
```

Open **`backend/.env`** and add your key:
```env
OPENAI_API_KEY=sk-your-openai-api-key-here
```

---

### Step 2: Start the Backend (FastAPI)

```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```
- **REST API**: `http://localhost:8000/threads`
- **Interactive Swagger Docs**: `http://localhost:8000/docs`
- **Security Audit & Redaction Metrics**: `http://localhost:8000/security/audit`

---

### Step 3: Start the Frontend (Vite + React)

In a new terminal window:
```bash
cd frontend
npm install
npm run dev
```
- **Web App**: Open **`http://localhost:5173/`** in your browser!

---

## 🧪 Verification & Security Testing

Run the automated test suites:

```bash
# Verify AI Task & Deadline Extraction
python tasks/verify.py

# Verify Security, PII Redaction, Token Encryption & Audit Logging
python tasks/verify_security.py
```

---

## 🛡️ Security, PII, & Privacy Features
- **Strict PII Redaction**: SSNs, Credit Cards (Luhn validated), Phone numbers, Secrets/API keys (`sk-...`), and Street addresses are scrubbed **before** prompts are sent to external LLM APIs (OpenAI).
- **Local Rehydration**: Redacted placeholders are re-hydrated locally for user draft replies.
- **Token Security**: OAuth 2.0 refresh tokens encrypted at rest using SHA-256 derived keys.
- **Audit Logging**: Real-time security metrics exposed at `GET /security/audit`.
