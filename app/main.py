from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.routers import threads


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

    # ── Routers ───────────────────────────────────────────────────────────────
    app.include_router(threads.router)

    # ── Health / root ─────────────────────────────────────────────────────────
    @app.get("/", tags=["health"], summary="Health check")
    def health() -> JSONResponse:
        return JSONResponse({"status": "ok", "version": app.version})

    return app


app = create_app()
