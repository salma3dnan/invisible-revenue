"""Same-origin interactive authentication with opaque, database-backed sessions."""

import hashlib
import hmac
import os
import re
import secrets
from datetime import datetime, timedelta, timezone
from threading import BoundedSemaphore
from typing import Annotated
from urllib.parse import urlsplit

from fastapi import APIRouter, HTTPException, Path, Request, Response
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import delete, insert, select, update
from sqlalchemy.exc import IntegrityError

from app.db import get_engine
from app.identity_schema import accounts, memberships, sessions
from app.models import Organization

router = APIRouter(prefix="/identity", tags=["identity"])
SESSION_SECONDS = 8 * 60 * 60
DUMMY_SALT = bytes(16)
HASH_SLOTS = BoundedSemaphore(2)
organizations = Organization.__table__


class Credentials(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=False)
    email: str = Field(max_length=254, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    password: str = Field(min_length=1, max_length=128)


class OrganizationInput(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    name: str = Field(min_length=2, max_length=120, pattern=r"^[^\x00-\x1f\x7f]+$")


def settings():
    origin = os.getenv("APP_ORIGIN", "http://localhost:3000")
    parsed = urlsplit(origin)
    if (parsed.scheme not in ("http", "https") or not parsed.hostname or parsed.username is not None
            or parsed.path or parsed.query or parsed.fragment
            or (parsed.scheme == "http" and parsed.hostname not in ("localhost", "127.0.0.1", "::1"))):
        raise RuntimeError("APP_ORIGIN must be an HTTPS origin or a loopback development origin")
    secure = parsed.scheme == "https"
    return origin, secure, "__Host-ir_session" if secure else "ir_session"


def origin_allowed(request):
    if request.headers.get("origin") != settings()[0]:
        raise HTTPException(403, "Request origin is not allowed.")
    if request.headers.get("content-type", "").split(";")[0].strip().lower() != "application/json":
        raise HTTPException(415, "Expected JSON.")


def now():
    return datetime.now(timezone.utc)


def aware(value):
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value


def password_digest(password, salt):
    with HASH_SLOTS:
        return hashlib.scrypt(password.encode(), salt=salt, n=2**17, r=8, p=1, dklen=32, maxmem=160 * 1024**2).hex()


def token_digest(token):
    return hashlib.sha256(token.encode("ascii")).hexdigest()


def request_digest(request):
    token = request.cookies.get(settings()[2], "")
    return token_digest(token) if re.fullmatch(r"[a-f0-9]{64}", token) else None


def authenticated(conn, request, *, lock=False):
    digest = request_digest(request)
    if digest is None:
        raise HTTPException(401, "Sign in to continue.")
    query = (select(accounts.c.id, accounts.c.email).join(sessions, sessions.c.account_id == accounts.c.id)
             .where(sessions.c.digest == digest, sessions.c.expires_at > now()))
    if lock:
        query = query.with_for_update(of=accounts)
    account = conn.execute(query).mappings().one_or_none()
    if account is None:
        raise HTTPException(401, "Sign in to continue.")
    return account


def issue_session(conn, request, account_id):
    previous = request_digest(request)
    # Rotate this account's existing session without touching other identities.
    conn.execute(delete(sessions).where(sessions.c.account_id == account_id,
                                        (sessions.c.expires_at <= now()) | (sessions.c.digest == previous)))
    token = secrets.token_hex(32)
    conn.execute(insert(sessions).values(digest=token_digest(token), account_id=account_id,
                                         expires_at=now() + timedelta(seconds=SESSION_SECONDS)))
    return token


def attach_session(response, token):
    _, secure, cookie = settings()
    response.set_cookie(cookie, token, max_age=SESSION_SECONDS, httponly=True,
                        secure=secure, samesite="strict", path="/")


def organization_membership(account_id):
    return (select(organizations.c.id, organizations.c.name, memberships.c.role)
            .join(memberships, memberships.c.organization_id == organizations.c.id)
            .where(memberships.c.account_id == account_id))


@router.post("/register", status_code=201)
def register(body: Credentials, request: Request, response: Response):
    if len(body.password) < 12:
        raise HTTPException(422, "Use a password with at least 12 characters.")
    salt = secrets.token_bytes(16)
    encoded = salt.hex() + ":" + password_digest(body.password, salt)
    try:
        with get_engine().begin() as conn:
            account_id = conn.scalar(insert(accounts).values(email=body.email.lower(), password_hash=encoded)
                                     .returning(accounts.c.id))
            token = issue_session(conn, request, account_id)
    except IntegrityError:
        raise HTTPException(409, "Account could not be created with these details.") from None
    attach_session(response, token)
    return {"authenticated": True}


@router.post("/login")
def login(body: Credentials, request: Request, response: Response):
    token = None
    with get_engine().begin() as conn:
        account = conn.execute(select(accounts).where(accounts.c.email == body.email.lower())
                               .with_for_update()).mappings().one_or_none()
        locked = account and account["retry_after"] and aware(account["retry_after"]) > now()
        if not locked:
            salt, expected = (account["password_hash"].split(":") if account else (DUMMY_SALT.hex(), "0" * 64))
            valid = hmac.compare_digest(password_digest(body.password, bytes.fromhex(salt)), expected)
            if account:
                if valid:
                    conn.execute(update(accounts).where(accounts.c.id == account["id"])
                                 .values(failed_logins=0, retry_after=None))
                    token = issue_session(conn, request, account["id"])
                else:
                    failures = 1 if account["retry_after"] else account["failed_logins"] + 1
                    conn.execute(update(accounts).where(accounts.c.id == account["id"])
                                 .values(failed_logins=failures,
                                         retry_after=now() + timedelta(minutes=5) if failures >= 5 else None))
    if token is None:
        raise HTTPException(401, "Email or password is incorrect, or sign-in is temporarily limited.")
    attach_session(response, token)
    return {"authenticated": True}


@router.post("/logout")
def logout(request: Request, response: Response):
    digest = request_digest(request)
    if digest:
        with get_engine().begin() as conn:
            # Match onboarding's account-first lock order.
            account_id = conn.scalar(select(sessions.c.account_id).where(sessions.c.digest == digest))
            if account_id is not None:
                conn.execute(select(accounts.c.id).where(accounts.c.id == account_id).with_for_update())
                conn.execute(delete(sessions).where(sessions.c.digest == digest))
    _, secure, cookie = settings()
    response.delete_cookie(cookie, path="/", secure=secure, httponly=True, samesite="strict")
    return {"authenticated": False}


@router.get("/session")
def session(request: Request):
    with get_engine().connect() as conn:
        account = authenticated(conn, request)
        rows = conn.execute(organization_membership(account["id"]).order_by(organizations.c.id)).mappings()
        return {"email": account["email"], "organizations": [dict(row) for row in rows]}


@router.post("/organizations", status_code=201)
def create_organization(body: OrganizationInput, request: Request):
    with get_engine().begin() as conn:
        if conn.dialect.name == "sqlite":
            conn.exec_driver_sql("BEGIN IMMEDIATE")
        account = authenticated(conn, request, lock=True)
        # Recheck after the account lock in case logout won the race.
        authenticated(conn, request)
        if conn.execute(organization_membership(account["id"])).first():
            raise HTTPException(409, "This account already belongs to an organization.")
        organization_id = conn.scalar(insert(organizations).values(name=body.name).returning(organizations.c.id))
        conn.execute(insert(memberships).values(account_id=account["id"], organization_id=organization_id, role="owner"))
    return {"id": organization_id, "name": body.name, "role": "owner"}


@router.get("/organizations/{organization_id}")
def get_organization(organization_id: Annotated[int, Path(ge=1, le=2147483647)], request: Request):
    with get_engine().connect() as conn:
        account = authenticated(conn, request)
        row = conn.execute(organization_membership(account["id"]).where(organizations.c.id == organization_id)
                           ).mappings().one_or_none()
        if row is None:
            raise HTTPException(404, "Organization not found.")
        return dict(row)
