"""Invisible Revenue application entry point."""

import logging

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.db import get_engine
from app.identity import origin_allowed, router as identity_router
from app.workspace.api import router as workspace_router

app = FastAPI(title="Invisible Revenue", version="0.1.0")


app.include_router(identity_router)
app.include_router(workspace_router)


@app.middleware("http")
async def private_identity_responses(request: Request, call_next):
    private = request.url.path.startswith(("/identity/", "/workspace/"))
    if private and request.method not in {"GET", "HEAD", "OPTIONS"}:
        try:
            origin_allowed(request)
        except HTTPException as error:
            return JSONResponse(status_code=error.status_code, content={"detail": error.detail},
                                headers={"Cache-Control": "private, no-store"})
    response = await call_next(request)
    if private:
        response.headers["Cache-Control"] = "private, no-store"
    return response


@app.exception_handler(RequestValidationError)
async def safe_validation_error(request: Request, error: RequestValidationError):
    # FastAPI's default validation response can echo submitted credentials.
    return JSONResponse(status_code=422, content={"detail": "Check the submitted fields and try again."})


@app.exception_handler(SQLAlchemyError)
async def safe_database_error(request: Request, error: SQLAlchemyError):
    logging.getLogger(__name__).warning("Database request failed (%s)", type(error).__name__)
    return JSONResponse(status_code=503, content={"detail": "The financial database is temporarily unavailable."},
                        headers={"Cache-Control": "private, no-store"})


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
