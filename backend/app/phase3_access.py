"""Credential issuance and verification for the offline tenant import service."""

import hashlib
import re
import secrets
from datetime import datetime, timezone

from sqlalchemy import func, insert, select

from app.phase3_schema import import_credentials


def issue_import_token(engine, organization_id, *, expires_at):
    """Trusted operator only. Returns the credential once for secure delivery."""
    if expires_at.tzinfo is None or expires_at <= datetime.now(timezone.utc):
        raise ValueError("Import credentials require a future timezone-aware expiration")
    token = secrets.token_hex(32)
    with engine.begin() as conn:
        conn.execute(insert(import_credentials).values(
            token_digest=hashlib.sha256(token.encode("ascii")).hexdigest(),
            organization_id=organization_id,
            expires_at=expires_at,
        ))
    return token


def require_import_access(conn, organization_id, token):
    if not isinstance(token, str) or re.fullmatch("[a-f0-9]{64}", token) is None:
        raise PermissionError("Import access denied")
    digest = hashlib.sha256(token.encode("ascii")).hexdigest()
    authorized = conn.scalar(
        select(import_credentials.c.organization_id)
        .where(import_credentials.c.token_digest == digest,
               import_credentials.c.organization_id == organization_id,
               import_credentials.c.revoked_at.is_(None),
               import_credentials.c.expires_at > func.current_timestamp())
        .with_for_update(read=True)
    )
    if authorized is None:
        raise PermissionError("Import access denied")
