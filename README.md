# AI-Email-Box-Assistant
# Summarization Microservice

AI-powered microservice for analyzing complete email threads and generating **context-aware summaries and importance scores**.

## What It Does

Given an email thread, the service:

* Generates a concise 2–3 sentence summary.
* Fact-checks the generated summary and self-corrects errors.
* Scores thread importance as **high / medium / low**.
* Provides a reason for the importance score.
* Uses an **agentic tool-calling workflow** to gather useful signals before deciding importance.

## Architecture

```text
                    Email Thread
                         |
             +-----------+-----------+
             |                       |
             v                       v
      summarize_thread()      score_importance()
             |                       |
       Generate Summary        Importance Agent
             |                       |
          Fact Critic        +-------+-------+
             |               |       |       |
       Correct if needed   Deadline Sender  Reply
             |              Tool    Tool    Tool
             |               |       |       |
             |               +-------+-------+
             |                       |
             |                 Final Verdict
             |                       |
             +-----------+-----------+
                         |
                         v
                  Enriched Thread
```

## Agentic Features

### Self-Correcting Summary

The summarizer follows:

```text
Generate → Critique → Correct if needed
```

The critic checks factual information such as **names, dates, deadlines, and requests** against the original thread.

### Tool-Using Importance Agent

The LLM can use deterministic Python tools:

* `parse_deadline()` — detects deadlines.
* `check_sender_domain()` — identifies internal/external senders.
* `is_reply_expected()` — detects whether a response/action is required.

The tool results are returned to the LLM before it produces the final importance verdict.

The agent loop is bounded to prevent uncontrolled tool execution.

## Thread-Level Processing

The service analyzes the **complete email thread**, not individual messages, preserving conversational context.

Example:

```text
Raj: Demo moved to Monday. Can you confirm?

Sara: Works for me. I'll send the invite.
       Please share the updated deck by Sunday.
```

The service can identify:

```text
Summary:
Demo moved to Monday; Sara will send the invite.
Updated deck is required by Sunday.

Importance:
HIGH
```

## Project Structure

```text
summarization/
├── shared/
│   ├── mock-data/threads.json
│   └── schema.md
├── src/
│   ├── main.py
│   ├── schema.py
│   ├── summarizer.py
│   └── tools.py
├── tests/
│   └── test_summarizer.py
├── .env.example
├── .gitignore
└── requirements.txt
```

## Setup

Create and activate Python 3.11 environment:

```bash
py -3.11 -m venv venv
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure `.env`:

```env
OPENAI_API_KEY=your_api_key
OPENAI_MODEL=gpt-4o-mini
COMPANY_DOMAINS=acmecorp.com
```

## Run

From the `summarization` directory:

```bash
python -m src.main
```

The verification script loads the first three threads from `shared/mock-data/threads.json` and displays the summaries, importance scores, self-corrections, and agent tool calls.

## Public Functions

```python
summarize_thread(thread, return_debug=False)
score_importance(thread, return_debug=False)
```

Normal calls return clean outputs for integration with the other microservices. `return_debug=True` exposes the AI/tool execution trail for development and hackathon demonstrations.

## Contribution

**P2 — Summarization & Importance Intelligence**

* LLM-based thread summarization
* Self-correcting factual verification
* Agentic importance scoring
* Deterministic tool integration
* Explainable importance reasoning
