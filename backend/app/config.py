"""Environment configuration for the technical foundation.

Never supply a silent production database fallback: the connection URL must be set
explicitly by the deployment or local .env file.
"""

import os
import re
from urllib.parse import urlsplit


def production_enabled() -> bool:
    return os.getenv("IR_ENVIRONMENT") == "production"


def app_origin(*, production: bool | None = None) -> str:
    if production is None:
        production = production_enabled()
    origin = os.getenv("APP_ORIGIN", "" if production else "http://localhost:3000")
    try:
        parsed = urlsplit(origin)
        hostname = parsed.hostname or ""
        if production:
            # A browser serializes the origin without an explicit default HTTPS port.
            labels = hostname.split(".")
            port = parsed.port
            canonical = f"https://{hostname}" + (f":{port}" if port and port != 443 else "")
            if (len(labels) < 2 or len(hostname) > 253 or not labels[-1][0:1].isalpha()
                    or not all(re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label)
                               for label in labels)
                    or origin != canonical):
                raise ValueError
        elif (not hostname or parsed.username is not None or parsed.path or parsed.query
              or parsed.fragment or parsed.scheme not in {"http", "https"}
              or (parsed.scheme == "http" and hostname not in {"localhost", "127.0.0.1", "::1"})):
            raise ValueError
    except ValueError:
        raise RuntimeError("APP_ORIGIN must be a canonical HTTPS origin in production") from None
    return origin


def database_url() -> str:
    """Return an explicitly configured database URL, without logging credentials."""
    value = os.environ.get("DATABASE_URL", "").strip()
    if not value:
        raise RuntimeError("DATABASE_URL is not configured")
    return value
