"""Invisible Revenue application entry point: foundation endpoints only."""

from fastapi import FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.db import get_engine

app = FastAPI(title="Invisible Revenue", version="0.1.0")


@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    """Liveness does not depend on the database and remains backward-compatible."""
    return {"status": "ok", "service": "invisible-revenue"}


@app.get("/health/ready", tags=["health"])
def readiness() -> dict[str, str]:
    """Return 503 until the configured database accepts an actual query."""
    try:
        with get_engine().connect() as connection:
            connection.execute(text("SELECT 1"))
    except (SQLAlchemyError, RuntimeError, OSError):
        # Never include the URL, password or driver exception in the response.
        raise HTTPException(status_code=503, detail="Database not ready") from None
    return {"status": "ready", "service": "invisible-revenue"}
