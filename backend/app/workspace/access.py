"""Session and membership boundary for the financial workspace."""

from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import insert, select

from app.identity import authenticated, now
from app.identity_schema import memberships
from app.workspace.schema import events

ZERO = Decimal("0.00")


def require_member(conn, request, organization_id, *, write=False):
    account = authenticated(conn, request, lock=write)
    if write:
        # Logout may have removed this session while we waited on the account lock.
        authenticated(conn, request)
    query = select(memberships.c.role).where(
        memberships.c.organization_id == organization_id, memberships.c.account_id == account["id"])
    role = conn.scalar(query.with_for_update(read=True) if write else query)
    if role is None:
        raise HTTPException(404, "Organization not found.")
    if write and role != "owner":
        raise HTTPException(403, "Organization owner permission is required.")
    return {**account, "role": role}


def audit(conn, organization_id, actor_id, action, detail, finding_id=None):
    conn.execute(insert(events).values(organization_id=organization_id, finding_id=finding_id,
                                       actor_id=actor_id, action=action, detail=detail, occurred_at=now()))
