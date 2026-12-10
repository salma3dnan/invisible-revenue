"""Interactive sessions and tenant membership over the actual HTTP contract."""

import os
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, delete, event, select, update

from app import identity
from app.identity_schema import accounts, memberships, metadata, sessions
from app.main import app


ORIGIN = "https://archive.example.test"
HEADERS = {"Origin": ORIGIN, "Content-Type": "application/json"}


@pytest.fixture(params=["sqlite", "postgresql"])
def identity_engine(request, monkeypatch, tmp_path):
    if request.param == "postgresql":
        url = os.environ.get("PHASE3_TEST_DATABASE_URL")
        if not url:
            pytest.skip("Requires disposable migrated PostgreSQL")
    else:
        url = f"sqlite:///{tmp_path / 'identity.sqlite3'}"
    engine = create_engine(url)
    if request.param == "sqlite":
        @event.listens_for(engine, "connect")
        def enable_foreign_keys(connection, record):
            connection.execute("PRAGMA foreign_keys=ON")
        metadata.create_all(engine)
    monkeypatch.setenv("APP_ORIGIN", ORIGIN)
    monkeypatch.setattr(identity, "get_engine", lambda: engine)
    yield engine
    if request.param == "postgresql":
        with engine.begin() as conn:
            ids = list(conn.scalars(select(memberships.c.organization_id).join(accounts)
                                    .where(accounts.c.email.like("%@identity-tests.invalid"))))
            for table in reversed(metadata.sorted_tables):
                if "organization_id" in table.c:
                    conn.execute(delete(table).where(table.c.organization_id.in_(ids)))
            conn.execute(delete(accounts).where(accounts.c.email.like("%@identity-tests.invalid")))
            conn.execute(delete(identity.organizations).where(identity.organizations.c.id.in_(ids)))
    engine.dispose()


def credentials():
    return {"email": f"{uuid4()}@identity-tests.invalid", "password": "fixture passphrase only"}


def client():
    return TestClient(app, base_url=ORIGIN, headers=HEADERS)


def register(browser):
    body = credentials()
    response = browser.post("/identity/register", json=body)
    assert response.status_code == 201
    return body, response


def test_sign_in_cookie_expiry_and_invalidation(identity_engine):
    browser = client()
    anonymous = browser.get("/identity/session")
    assert anonymous.status_code == 401
    assert anonymous.headers["Cache-Control"] == "private, no-store"
    body, response = register(browser)
    cookie = response.headers["set-cookie"]
    assert cookie.startswith("__Host-ir_session=")
    assert all(flag in cookie.lower() for flag in ("httponly", "secure", "samesite=strict", "path=/"))
    old = browser.cookies.get("__Host-ir_session")
    with identity_engine.connect() as conn:
        account = conn.execute(select(accounts).where(accounts.c.email == body["email"])).mappings().one()
        assert body["password"] not in account["password_hash"]
        assert conn.scalar(select(sessions.c.digest).where(sessions.c.account_id == account["id"])) == identity.token_digest(old)
    assert browser.post("/identity/logout", json={}).status_code == 200
    assert client().get("/identity/session", cookies={"__Host-ir_session": old}).status_code == 401
    assert browser.post("/identity/login", json={**body, "password": "incorrect"}).status_code == 401
    assert browser.post("/identity/login", json=body).status_code == 200
    token = browser.cookies.get("__Host-ir_session")
    assert token != old
    with identity_engine.begin() as conn:
        conn.execute(update(sessions).where(sessions.c.digest == identity.token_digest(token))
                     .values(expires_at=identity.now() - timedelta(seconds=1)))
    assert browser.get("/identity/session").status_code == 401


def test_validation_and_tenant_authorization(identity_engine):
    owner, stranger = client(), client()
    register(owner)
    register(stranger)
    assert owner.get("/identity/session").json()["organizations"] == []
    assert owner.post("/identity/organizations", json={"name": "  "}).status_code == 422
    created = owner.post("/identity/organizations", json={"name": "North Archive"})
    assert created.status_code == 201
    organization = created.json()
    assert organization["role"] == "owner"
    path = f"/identity/organizations/{organization['id']}"
    assert owner.get(path).json() == organization
    assert stranger.get(path).status_code == 404
    assert client().get(path).status_code == 401
    assert stranger.post("/identity/organizations", json={"name": "B", "organization_id": organization["id"],
                                                           "role": "owner"}).status_code == 422
    assert stranger.get("/identity/session").json()["organizations"] == []
    assert owner.post("/identity/organizations", json={"name": "Second Archive"}).status_code == 409
    assert owner.get("/identity/session").json()["organizations"] == [organization]


def test_csrf_and_sensitive_response_handling(identity_engine):
    browser = client()
    body = credentials()
    assert browser.post("/identity/register", headers={"Origin": "https://foreign.invalid"}, json=body).status_code == 403
    assert browser.post("/identity/register", headers={"Origin": "null"}, json=body).status_code == 403
    assert browser.post("/identity/register", headers={"Content-Type": "text/plain"}, content="{}").status_code == 415
    invalid = browser.post("/identity/register", json={**body, "password": "x" * 130})
    assert invalid.status_code == 422 and "x" * 15 not in invalid.text
    _, result = register(browser)
    assert result.headers["Cache-Control"] == "private, no-store"
    blocked = browser.post("/identity/logout", headers={"Origin": "https://foreign.invalid"}, json={})
    assert blocked.status_code == 403
    assert browser.get("/identity/session").status_code == 200


def test_repeatable_onboarding_under_concurrency(identity_engine):
    browser = client()
    register(browser)
    token = browser.cookies.get("__Host-ir_session")

    def create(index):
        other = client()
        other.cookies.set("__Host-ir_session", token)
        return other.post("/identity/organizations", json={"name": f"Archive {index}"}).status_code

    with ThreadPoolExecutor(2) as executor:
        assert sorted(executor.map(create, range(2))) == [201, 409]
    assert len(browser.get("/identity/session").json()["organizations"]) == 1


def test_repeated_invalid_sign_in_temporarily_locks_account(identity_engine):
    browser = client()
    body, _ = register(browser)
    browser.post("/identity/logout", json={})
    for _ in range(5):
        assert browser.post("/identity/login", json={**body, "password": "wrong password"}).status_code == 401
    assert browser.post("/identity/login", json=body).status_code == 401
    with identity_engine.begin() as conn:
        conn.execute(update(accounts).where(accounts.c.email == body["email"])
                     .values(retry_after=identity.now() - timedelta(seconds=1)))
    assert browser.post("/identity/login", json=body).status_code == 200
