#!/usr/bin/env bash
set -euo pipefail
umask 077
destination=${1:?usage: backup.sh ABSOLUTE_DUMP_PATH}
[[ "$destination" = /* ]] || { echo "Use an absolute backup path" >&2; exit 2; }
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
compose=(docker compose --env-file "${IR_ENV_FILE:?set IR_ENV_FILE}" -f "$root/compose.yml")
temporary=$(mktemp -- "${destination}.XXXXXX")
trap 'rm -f -- "$temporary"' EXIT
"${compose[@]}" exec -T db pg_dump -U postgres -Fc -d invisible_revenue > "$temporary"
"${compose[@]}" exec -T db pg_restore --list < "$temporary" >/dev/null
ln -- "$temporary" "$destination"
echo "Database archive saved to $destination"
