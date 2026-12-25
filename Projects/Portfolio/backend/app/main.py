"""FastAPI application entry point.

Serves the content API. The site itself is static files on Cloudflare and does
not call this; it is here for the model endpoints that come later.

    py run.py     api on :8000
"""

from __future__ import annotations

import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .routers import content as content_router

# The frontend is always a different origin: Vite locally, Cloudflare live.
DEV_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app = FastAPI(
    title="Vihang Shah — Portfolio API",
    description="Content for vihangshah.ca",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=DEV_ORIGINS + [o for o in os.getenv("PORTFOLIO_ORIGINS", "").split(",") if o],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

app.include_router(content_router.router)


@app.get("/api/health", tags=["meta"])
def health() -> dict:
    return {"status": "ok"}
