#!/usr/bin/env bash
# Run the host-installed copy with an exact, CI-verified deployment-branch SHA.
set -euo pipefail
umask 077
sha=${1:?usage: release.sh COMMIT_SHA}
[[ "$sha" =~ ^[0-9a-f]{40}$ ]] || exit 2
root=${IR_RELEASE_ROOT:-/srv/invisible-revenue}
mkdir -p "$root/releases" "$root/backups"
export IR_ENV_FILE="$root/production.env"
export COMPOSE_PROJECT_NAME=invisible-revenue
test -r "$IR_ENV_FILE"
exec 9>"$root/release.lock"
flock 9

verify_gateway() {
    local host status
    host=$("$@" exec -T gateway printenv IR_PUBLIC_HOST) || return 1
    [[ "$host" =~ ^[a-z0-9.-]+$ ]] || return 1
    status=$(curl --silent --show-error --fail --retry 12 --retry-all-errors --retry-delay 5 \
        --max-time 10 --noproxy "$host" --resolve "$host:443:127.0.0.1" \
        --output /dev/null --write-out '%{http_code}' "https://$host/") || return 1
    [[ "$status" = 200 ]]
}

git -C "$root/source" fetch origin phase10-deployment
git -C "$root/source" merge-base --is-ancestor "$sha" FETCH_HEAD
candidate="$root/releases/$sha"
if [[ ! -d "$candidate" ]]; then
    git -C "$root/source" worktree add --detach "$candidate" "$sha"
fi
test "$(git -C "$candidate" rev-parse HEAD)" = "$sha"
test -z "$(git -C "$candidate" status --porcelain)"
compose=(docker compose --env-file "$IR_ENV_FILE" -f "$candidate/deploy/compose.yml")
"${compose[@]}" config -q
"${compose[@]}" build
"${compose[@]}" pull --ignore-buildable

previous=
if [[ -f "$root/current" ]]; then
    read -r previous < "$root/current"
    [[ "$previous" =~ ^[0-9a-f]{40}$ ]]
fi
if [[ -n "$previous" ]]; then
    "${compose[@]}" stop gateway
    if ! bash "$candidate/deploy/backup.sh" "$root/backups/$(date -u +%Y%m%dT%H%M%S%NZ)-$previous.dump"; then
        "${compose[@]}" start gateway
        exit 1
    fi
fi
if "${compose[@]}" up -d --wait --wait-timeout 180 && verify_gateway "${compose[@]}"; then
    printf '%s\n' "$sha" > "$root/current.next"
    mv -f -- "$root/current.next" "$root/current"
    exit 0
fi

"${compose[@]}" stop gateway
if [[ -n "$previous" ]] && git -C "$root/source" diff --quiet "$previous" "$sha" -- backend/migrations; then
    rollback=(docker compose --env-file "$IR_ENV_FILE" -f "$root/releases/$previous/deploy/compose.yml")
    if "${rollback[@]}" up -d --build --wait --wait-timeout 180 && verify_gateway "${rollback[@]}"; then
        echo "Release failed and the previous application was restored" >&2
        exit 1
    fi
    "${compose[@]}" stop gateway
fi
echo "Release failed. Inspect migrations and the pre-release archive before reopening the gateway." >&2
exit 1
