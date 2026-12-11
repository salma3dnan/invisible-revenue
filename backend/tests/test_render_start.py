import pytest
from alembic.util import CommandError
from sqlalchemy.exc import OperationalError

from app import render_start

BASE_URL = "postgresql+psycopg://demo_user:escaped%40password@ep-fixture.us-east-1.aws.neon.tech/neondb"
PARAMETERS = f"sslmode=verify-full&sslrootcert={render_start.CA_BUNDLE}&channel_binding=require"
GATE_HASH = "$2b$12$" + "." * 53


@pytest.fixture(autouse=True)
def render_environment(monkeypatch):
    monkeypatch.delenv("RENDER_EXTERNAL_URL", raising=False)
    for key, value in {
        "IR_ENVIRONMENT": "production",
        "APP_ORIGIN": "https://invisible-revenue.onrender.com",
        "DATABASE_URL": f"{BASE_URL}?{PARAMETERS}",
        "IR_GATE_USER": "demo",
        "IR_GATE_HASH": GATE_HASH,
        "PORT": "10000",
    }.items():
        monkeypatch.setenv(key, value)
    # The Docker smoke test exercises the real system bundle in the Render image.
    monkeypatch.setattr(render_start.Path, "is_file", lambda path: True)
    monkeypatch.setattr(render_start.os, "access", lambda path, mode: True)


@pytest.mark.parametrize("port", ["1024", "10000", "11000", "65535"])
def test_render_config_accepts_valid_listeners(monkeypatch, port):
    monkeypatch.setenv("PORT", port)
    assert render_start.configuration_errors() == []


@pytest.mark.parametrize("matches", [True, False])
def test_render_origin_matches_provider_url(monkeypatch, matches):
    url = "https://invisible-revenue.onrender.com" if matches else "https://other-service.onrender.com"
    monkeypatch.setenv("RENDER_EXTERNAL_URL", url)
    assert render_start.configuration_errors() == ([] if matches else [
        "APP_ORIGIN must match the HTTPS URL assigned to this Render service."
    ])


def test_accepts_provider_encoded_credentials_and_certificate_path():
    assert render_start.database_errors(f"{BASE_URL.replace('/neondb', ':5432/neondb')}?"
                                        f"{PARAMETERS.replace('/', '%2F')}") == []


@pytest.mark.parametrize(("key", "value", "expected"), [
    ("IR_ENVIRONMENT", None, "IR_ENVIRONMENT must be production"),
    ("APP_ORIGIN", None, "APP_ORIGIN must be the exact assigned HTTPS origin"),
    ("APP_ORIGIN", "http://localhost:3000", "APP_ORIGIN"),
    ("APP_ORIGIN", "http://example.onrender.com", "APP_ORIGIN"),
    ("APP_ORIGIN", "https://example.onrender.com/", "APP_ORIGIN"),
    ("APP_ORIGIN", "https://example.onrender.com:443", "APP_ORIGIN"),
    ("APP_ORIGIN", "https://example.onrender.com/path?query=1", "APP_ORIGIN"),
    ("APP_ORIGIN", "https://example.onrender.com#fragment", "APP_ORIGIN"),
    ("APP_ORIGIN", "https://user:pass@example.onrender.com", "APP_ORIGIN"),
    ("APP_ORIGIN", "https://example.onrender.com\n", "APP_ORIGIN"),
    ("APP_ORIGIN", '"https://example.onrender.com"', "APP_ORIGIN"),
    ("APP_ORIGIN", "https://Example.onrender.com", "APP_ORIGIN"),
    ("IR_GATE_USER", None, "IR_GATE_USER"),
    ("IR_GATE_USER", "two words", "IR_GATE_USER"),
    ("IR_GATE_USER", "demo\n", "IR_GATE_USER"),
    ("IR_GATE_HASH", None, "IR_GATE_HASH"),
    ("IR_GATE_HASH", f"'{GATE_HASH}'", "IR_GATE_HASH"),
    ("IR_GATE_HASH", f"{GATE_HASH}\n", "IR_GATE_HASH"),
    ("IR_GATE_HASH", GATE_HASH[:-1], "IR_GATE_HASH"),
    ("IR_GATE_HASH", GATE_HASH.replace("$12$", "$03$"), "IR_GATE_HASH"),
    ("IR_GATE_HASH", GATE_HASH.replace("$12$", "$32$"), "IR_GATE_HASH"),
    ("PORT", None, "PORT must be a decimal port"),
    ("PORT", "0", "PORT must be a decimal port"),
    ("PORT", "1023", "PORT must be a decimal port"),
    ("PORT", "65536", "PORT must be a decimal port"),
    ("PORT", "10000 ", "PORT must be a decimal port"),
    ("PORT", "08080", "PORT must be a decimal port"),
    ("PORT", "3000", "PORT cannot be 3000 or 8000"),
    ("PORT", "8000", "PORT cannot be 3000 or 8000"),
    ("PORT", "18012", "Render reserves those ports"),
    ("PORT", "18013", "Render reserves those ports"),
    ("PORT", "19099", "Render reserves those ports"),
])
def test_invalid_environment(monkeypatch, key, value, expected):
    if value is None:
        monkeypatch.delenv(key)
    else:
        monkeypatch.setenv(key, value)
    errors = render_start.configuration_errors()
    assert len(errors) == 1
    assert expected in errors[0]


@pytest.mark.parametrize(("value", "expected"), [
    ("", "is required"),
    ("not-a-database-url", "could not be parsed"),
    (f"'{BASE_URL}?{PARAMETERS}'", "without literal quotes"),
    (f" {BASE_URL}?{PARAMETERS}", "without literal quotes"),
    (f"{BASE_URL}?{PARAMETERS}\n", "without literal quotes"),
    (f"{BASE_URL}?{PARAMETERS.replace('&', '& ', 1)}", "without literal quotes"),
    (f"{BASE_URL.replace('%40', '%GG')}?{PARAMETERS}", "invalid percent escape"),
    (f"{BASE_URL.replace('%40', '#')}?{PARAMETERS}", "unescaped #"),
    (f"{BASE_URL.replace('%40', '@')}?{PARAMETERS}", "Percent-encode reserved"),
    (f"{BASE_URL.replace('+psycopg', '')}?{PARAMETERS}", "driver must be"),
    (f"{BASE_URL.replace('demo_user:escaped%40password', 'demo_user')}?{PARAMETERS}", "role and password"),
    (f"{BASE_URL.replace('ep-fixture', 'ep-fixture-pooler')}?{PARAMETERS}", "pooled endpoint"),
    (f"{BASE_URL.replace('aws.neon.tech', 'aws.example.org')}?{PARAMETERS}", "direct Neon endpoint"),
    (f"{BASE_URL.replace('/neondb', '')}?{PARAMETERS}", "one database name"),
    (f"{BASE_URL.replace('/neondb', ':6543/neondb')}?{PARAMETERS}", "PostgreSQL port 5432"),
    (f"{BASE_URL.replace('/neondb', ':text/neondb')}?{PARAMETERS}", "could not be parsed"),
    (f"{BASE_URL}?{PARAMETERS.replace('verify-full', 'require')}", "sslmode=verify-full"),
    (f"{BASE_URL}?{PARAMETERS}&sslmode=", "sslmode=verify-full"),
    (f"{BASE_URL}?{PARAMETERS.replace('sslrootcert', 'sslrootcer')}", "sslrootcert="),
    (f"{BASE_URL}?{PARAMETERS.replace(render_start.CA_BUNDLE, 'system')}", "sslrootcert="),
    (f"{BASE_URL}?{PARAMETERS.replace('channel_binding=require', 'channel_binding=prefer')}", "channel_binding=require"),
    (f"{BASE_URL}?{PARAMETERS.replace('&channel_binding=require', '')}", "channel_binding=require"),
    (f"{BASE_URL}?{PARAMETERS}&hostaddr=192.0.2.1", "unsupported or malformed"),
    (f"{BASE_URL}?{PARAMETERS}&host=other.example", "unsupported or malformed"),
    (f"{BASE_URL}?{PARAMETERS}&broken", "unsupported or malformed"),
])
def test_invalid_database_url(value, expected):
    assert any(expected in error for error in render_start.database_errors(value))


def test_unreadable_ca_bundle(monkeypatch):
    monkeypatch.setattr(render_start.os, "access", lambda path, mode: False)
    assert render_start.configuration_errors() == [
        "The Render image cannot read its system CA bundle for DATABASE_URL."
    ]


def test_reports_all_independent_errors_before_migrating(monkeypatch, capsys):
    monkeypatch.setenv("APP_ORIGIN", "invalid-origin.example")
    monkeypatch.setenv("DATABASE_URL", f"{BASE_URL}?sslmode=require")
    monkeypatch.setenv("IR_GATE_HASH", "private-gate-marker")
    monkeypatch.setenv("PORT", "8000")
    monkeypatch.setattr(render_start.command, "upgrade", lambda *args: pytest.fail("Unexpected migration"))
    assert render_start.main() == 1
    output = capsys.readouterr().err
    for requirement in ("APP_ORIGIN", "sslmode=verify-full", "sslrootcert=", "channel_binding=require",
                        "IR_GATE_HASH", "PORT cannot"):
        assert requirement in output
    for private_value in ("invalid-origin.example", "private-gate-marker", "demo_user", "escaped",
                          "ep-fixture"):
        assert private_value not in output


@pytest.mark.parametrize(("error", "expected"), [
    (OperationalError(None, None, RuntimeError("certificate verification failed")), "TLS verification failed"),
    (OperationalError(None, None, RuntimeError("channel binding required")), "channel binding failed"),
    (OperationalError(None, None, RuntimeError("password authentication failed")), "authentication failed"),
    (OperationalError(None, None, RuntimeError('database "missing" does not exist')), "could not be found"),
    (OperationalError(None, None, RuntimeError("connection timed out")), "connection failed"),
    (CommandError("schema migration failed"), "Database migration failed"),
])
def test_reports_migration_failure_without_exception_details(monkeypatch, capsys, error, expected):
    def fail(config, revision):
        detail = error.orig if isinstance(error, OperationalError) else error
        detail.args = (f"{detail.args[0]} private-connection-marker",)
        raise error

    monkeypatch.setattr(render_start.command, "upgrade", fail)
    assert render_start.main() == 1
    output = capsys.readouterr().err
    assert expected in output
    assert "private-connection-marker" not in output
    assert "Traceback" not in output
