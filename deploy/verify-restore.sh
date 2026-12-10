#!/usr/bin/env bash
set -euo pipefail
dump=${1:?usage: verify-restore.sh DUMP_PATH EXPECTED_STATE}
expected=${2:?set expected state returned by verify-state.sql}
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
container=$(docker run -d --network none --tmpfs /var/lib/postgresql/data \
    -e POSTGRES_HOST_AUTH_METHOD=trust -e POSTGRES_DB=invisible_revenue postgres:16)
trap 'docker rm -f "$container" >/dev/null' EXIT
for attempt in {1..30}; do
    if docker exec "$container" pg_isready -h 127.0.0.1 -U postgres -d invisible_revenue >/dev/null; then
        break
    fi
    sleep 1
done
docker exec -i "$container" pg_restore --exit-on-error --no-owner --no-acl \
    -U postgres -d invisible_revenue < "$dump"
actual=$(docker exec -i "$container" psql -XAt -v ON_ERROR_STOP=1 -U postgres \
    -d invisible_revenue < "$root/verify-state.sql")
[[ "$actual" = "$expected" ]] || { echo "Restored migration or row controls differ" >&2; exit 1; }
printf '%s\n' 'Isolated PostgreSQL restoration matches schema and recovery controls.'
