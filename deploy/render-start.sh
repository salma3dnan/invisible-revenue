#!/usr/bin/env bash
set -euo pipefail

python -m app.render_start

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
