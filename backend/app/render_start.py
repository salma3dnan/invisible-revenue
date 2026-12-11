"""Validate the Render deployment and migrate before accepting traffic."""

import os
import re
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from alembic import command
from alembic.config import Config
from alembic.util import CommandError
from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError, OperationalError, SQLAlchemyError

from app.config import app_origin

CA_BUNDLE = "/etc/ssl/certs/ca-certificates.crt"
NEON_ENDPOINT = re.compile(r"ep-[a-z0-9-]+(?:\.[a-z0-9-]+)+\.neon\.tech")


def database_errors(value: str) -> list[str]:
    if not value:
        return ["DATABASE_URL is required."]
    if re.search(r"""[^\x21-\x7e]|["'<>\\]""", value):
        return ["DATABASE_URL must be a single URL without literal quotes, whitespace or non-URL characters. Percent-encode credentials."]
    if re.search(r"%(?![0-9a-fA-F]{2})", value) or "#" in value:
        return ["DATABASE_URL contains an invalid percent escape or an unescaped # character. Percent-encode credentials."]

    try:
        parsed = urlsplit(value)
        port = parsed.port
        url = make_url(value)
    except (ValueError, ArgumentError):
        return ["DATABASE_URL could not be parsed. Check the scheme, credentials, endpoint and query separators."]

    errors = []
    if url.drivername != "postgresql+psycopg":
        errors.append("DATABASE_URL driver must be postgresql+psycopg://.")
    if not (url.username and url.password) or parsed.netloc.count("@") != 1:
        errors.append("DATABASE_URL must include the Neon role and password. Percent-encode reserved characters in credentials.")
    if not url.database or "/" in url.database:
        errors.append("DATABASE_URL must include one database name in the URL path.")

    host = url.host or ""
    if host.split(".")[0].endswith("-pooler"):
        errors.append("DATABASE_URL uses a pooled endpoint. In Neon, turn off connection pooling and copy the direct connection string.")
    elif not NEON_ENDPOINT.fullmatch(host) or host != parsed.hostname:
        errors.append("DATABASE_URL must use a direct Neon endpoint hostname.")
    if port not in (None, 5432):
        errors.append("DATABASE_URL must use Neon's PostgreSQL port 5432 or omit the port.")

    # SQLAlchemy forwards query parameters to psycopg, where keys such as host
    # and dbname could override the validated authority and path.
    expected = {
        "sslmode": ("verify-full", "DATABASE_URL must set sslmode=verify-full exactly once."),
        "sslrootcert": (CA_BUNDLE, "DATABASE_URL must set sslrootcert=/etc/ssl/certs/ca-certificates.crt exactly once."),
        "channel_binding": ("require", "DATABASE_URL must set channel_binding=require exactly once."),
    }
    parameters = parse_qs(parsed.query, keep_blank_values=True)
    for key, (required, message) in expected.items():
        if parameters.get(key) != [required]:
            errors.append(message)
    if parameters.keys() - expected.keys() or (
        parsed.query and any("=" not in item for item in parsed.query.split("&"))
    ):
        errors.append("DATABASE_URL has unsupported or malformed query parameters. Use sslmode, sslrootcert and channel_binding.")
    if parameters.get("sslrootcert") == [CA_BUNDLE] and not (
        Path(CA_BUNDLE).is_file() and os.access(CA_BUNDLE, os.R_OK)
    ):
        errors.append("The Render image cannot read its system CA bundle for DATABASE_URL.")

    return errors


def configuration_errors() -> list[str]:
    errors = []
    if os.getenv("IR_ENVIRONMENT") != "production":
        errors.append("IR_ENVIRONMENT must be production in the Render container.")
    try:
        origin = app_origin(production=True)
    except RuntimeError:
        errors.append("APP_ORIGIN must be the exact assigned HTTPS origin with no path, trailing slash, quotes or whitespace.")
    else:
        assigned_url = os.getenv("RENDER_EXTERNAL_URL")
        if assigned_url and origin != assigned_url:
            errors.append("APP_ORIGIN must match the HTTPS URL assigned to this Render service.")

    errors.extend(database_errors(os.getenv("DATABASE_URL", "")))

    if not re.fullmatch(r"[A-Za-z0-9_.-]+", os.getenv("IR_GATE_USER", "")):
        errors.append("IR_GATE_USER must contain only ASCII letters, digits, dots, underscores or hyphens.")
    if not re.fullmatch(r"\$2[aby]\$(?:0[4-9]|[12][0-9]|3[01])\$[./A-Za-z0-9]{53}", os.getenv("IR_GATE_HASH", "")):
        errors.append("IR_GATE_HASH must be a complete bcrypt hash with cost 04–31 and no surrounding quotes or whitespace.")

    port = os.getenv("PORT", "")
    if not re.fullmatch(r"[1-9][0-9]{0,4}", port) or not 1024 <= int(port) <= 65535:
        errors.append("PORT must be a decimal port from 1024 to 65535. Render defaults to 10000.")
    elif int(port) in (3000, 8000):
        errors.append("PORT cannot be 3000 or 8000 because the private Next.js and FastAPI listeners use those ports.")
    elif int(port) in (18012, 18013, 19099):
        errors.append("PORT cannot be 18012, 18013 or 19099 because Render reserves those ports.")

    return errors


def migration_error(error: OperationalError) -> str:
    # libpq sometimes reports a connection failure without a SQLSTATE. Use
    # its text only for classification. It can contain private connection data.
    detail = str(error.orig).lower()
    if "channel binding" in detail:
        return "Database channel binding failed. Check the direct Neon endpoint and channel_binding=require."
    if "certificate" in detail or "ssl error" in detail or "tls" in detail:
        return "Database TLS verification failed. Check the Neon endpoint hostname and trusted CA bundle."
    if getattr(error.orig, "sqlstate", None) == "28P01" or "authentication failed" in detail:
        return "Database authentication failed. Check the Neon role and password in Render."
    if "does not exist" in detail and "database" in detail:
        return "The configured database could not be found. Check the Neon database name in Render."
    return "Database connection failed during migration. Check Neon project availability and connectivity from Render."


def main() -> int:
    errors = configuration_errors()
    if errors:
        for message in errors:
            print(f"Render startup: {message}", file=sys.stderr)
        return 1

    print("Render startup: Configuration validated. Applying database migrations.", file=sys.stderr)
    try:
        command.upgrade(Config("alembic.ini"), "head")
    except OperationalError as error:
        print(f"Render startup: {migration_error(error)}", file=sys.stderr)
        return 1
    except (SQLAlchemyError, CommandError, ValueError, OSError):
        print("Render startup: Database migration failed. Check the schema revision and database role permissions.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
