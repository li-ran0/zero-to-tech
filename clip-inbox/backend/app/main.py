import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import ALLOWED_ORIGINS
from .db import init_db
from .routers import inbox


def create_app() -> FastAPI:
    app = FastAPI(title="Clip Inbox API", version="0.1.0")

    @app.on_event("startup")
    def _startup() -> None:
        init_db()

    app.add_middleware(
        CORSMiddleware,
        allow_origins=ALLOWED_ORIGINS,
        allow_methods=["GET", "POST", "DELETE"],
        allow_headers=["*"],
    )

    @app.get("/api/inbox/health")
    def health() -> dict:
        return {"ok": True, "token_required": bool(os.getenv("INBOX_TOKEN", "").strip())}

    app.include_router(inbox.router, prefix="/api/inbox")
    return app


app = create_app()