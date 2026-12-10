#!/usr/bin/env bash
set -euo pipefail

python - <<'PY'
import os
import re

from sqlalchemy.engine import make_url

from app.config import app_origin, database_url

try:
    app_origin()
    url = make_url(database_url())
    if (
        url.drivername != "postgresql+psycopg"
        or not (url.host or "").endswith(".neon.tech")
        or (url.host or "").split(".")[0].endswith("-pooler")
        or url.query.get("sslmode") != "verify-full"
        or url.query.get("sslrootcert") != "/etc/ssl/certs/ca-certificates.crt"
        or not re.fullmatch(r"[A-Za-z0-9_.-]+", os.environ.get("IR_GATE_USER", ""))
        or not re.fullmatch(r"\$2[aby]\$\d{2}\$[./A-Za-z0-9]{53}", os.environ.get("IR_GATE_HASH", ""))
        or not re.fullmatch(r"[1-9][0-9]{0,4}", os.environ.get("PORT", ""))
        or not 1024 <= int(os.environ["PORT"]) <= 65535
        or int(os.environ["PORT"]) in (3000, 8000)
    ):
        raise ValueError
except Exception:
    raise SystemExit("Invalid hosted origin, database TLS, demo gate or listener configuration.") from None
PY

python -m alembic upgrade head

pids=()
cleanup() {
    trap - EXIT TERM INT
    if (( ${#pids[@]} )); then
        kill "${pids[@]}" 2>/dev/null || true
        wait "${pids[@]}" 2>/dev/null || true
    fi
}
trap cleanup EXIT
trap 'exit 0' TERM INT

python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-access-log &
pids+=("$!")
HOSTNAME=127.0.0.1 PORT=3000 node /app/frontend/server.js &
pids+=("$!")
caddy run --adapter caddyfile --config /app/Caddyfile.render &
pids+=("$!")
wait -n "${pids[@]}" || exit "$?"
exit 1
