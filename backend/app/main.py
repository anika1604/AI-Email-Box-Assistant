from __future__ import annotations

import os
from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

# Load .env from the backend directory (picks up OPENAI_API_KEY etc.)
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

import sys

# Add repo root to sys.path so sibling directories (tasks, summarization, ingestion) are importable
_repo_root = Path(__file__).resolve().parent.parent.parent
if str(_repo_root) not in sys.path:
    sys.path.insert(0, str(_repo_root))
if str(_repo_root / "tasks") not in sys.path:
    sys.path.insert(0, str(_repo_root / "tasks"))

from app.config import get_settings
from app.routers import threads
from app.routers import ai_router
from app.routers import security_router


# ---------------------------------------------------------------------------
# Lifespan — runs on startup / shutdown
# ---------------------------------------------------------------------------


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Pre-warm the data store on startup so the first request is fast."""
    from app.data import store as _store

    _store._ensure_loaded()
    yield
    # Shutdown: nothing to clean up for in-memory store.
    # Add DB connection pool teardown here when swapping to a real DB.


# ---------------------------------------------------------------------------
# App factory
# ---------------------------------------------------------------------------


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title="Email AI Backend",
        description=(
            "REST API serving email thread data for the AI email assistant hackathon. "
            "P5 (Backend/Infra) — mock-backed, swap-ready for real DB + AI pipeline."
        ),
        version="0.1.0",
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )

    # ── CORS ─────────────────────────────────────────────────────────────────
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # -- Routers ---------------------------------------------------------------
    app.include_router(threads.router)
    app.include_router(ai_router.router)
    app.include_router(security_router.router)

    # ── Health / root ─────────────────────────────────────────────────────────
    @app.get("/", tags=["health"], summary="Health check")
    def health() -> JSONResponse:
        return JSONResponse({"status": "ok", "version": app.version})

    return app


app = create_app()
