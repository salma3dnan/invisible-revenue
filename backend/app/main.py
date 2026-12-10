"""Invisible Revenue application entry point."""

import logging
from contextlib import asynccontextmanager
from functools import lru_cache
from pathlib import Path
from time import monotonic

from alembic.config import Config
from alembic.script import ScriptDirectory

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.config import app_origin, database_url, production_enabled
from app.db import get_engine
from app.identity import origin_allowed, router as identity_router
from app.workspace.api import router as workspace_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    if production_enabled():
        app_origin()
        if not database_url().startswith("postgresql+psycopg://"):
            raise RuntimeError("Production requires a PostgreSQL psycopg connection")
    yield


@lru_cache(maxsize=1)
def expected_database_revision() -> str:
    config = Config()
    config.set_main_option("script_location", str(Path(__file__).resolve().parents[1] / "migrations"))
    return ScriptDirectory.from_config(config).get_current_head()


expose_api_docs = not production_enabled()
app = FastAPI(title="Invisible Revenue", version="0.1.0", lifespan=lifespan,
              openapi_url="/openapi.json" if expose_api_docs else None)
request_log = logging.getLogger("uvicorn.error")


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


@app.middleware("http")
async def production_request_log(request: Request, call_next):
    if not production_enabled():
        return await call_next(request)
    started = monotonic()
    status = 500
    try:
        response = await call_next(request)
        status = response.status_code
        return response
    finally:
        if request.url.path not in {"/health", "/health/ready"} or status >= 400:
            route = getattr(request.scope.get("route"), "path", "unmatched")
            request_log.info("request route=%s status=%d elapsed_ms=%.1f",
                             route, status, (monotonic() - started) * 1000)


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
            if production_enabled():
                revisions = connection.execute(text("SELECT version_num FROM alembic_version")).scalars().all()
                if revisions != [expected_database_revision()]:
                    raise RuntimeError("Schema revision mismatch")
            else:
                connection.execute(text("SELECT 1"))
    except (SQLAlchemyError, RuntimeError, OSError):
        # Never include the URL, password or driver exception in the response.
        raise HTTPException(status_code=503, detail="Database not ready") from None
    return {"status": "ready", "service": "invisible-revenue"}
