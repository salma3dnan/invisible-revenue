"""Environment configuration for the technical foundation.

Never supply a silent production database fallback: the connection URL must be set
explicitly by the deployment or local .env file.
"""

import os


def database_url() -> str:
    """Return an explicitly configured database URL, without logging credentials."""
    value = os.environ.get("DATABASE_URL", "").strip()
    if not value:
        raise RuntimeError("DATABASE_URL is not configured")
    return value
