#!/usr/bin/env bash
# Run only against the disposable CI project and its internal CA.
set -euo pipefail
umask 077
export COMPOSE_PROJECT_NAME=ir-phase10-ci
export IR_ENV_FILE="$RUNNER_TEMP/ir-production.env"
export IR_BROWSER_GATE_USER=demo
IR_BROWSER_GATE_PASSWORD=$(openssl rand -hex 24)
export IR_BROWSER_GATE_PASSWORD
echo "::add-mask::$IR_BROWSER_GATE_PASSWORD"
gateway_hash=$(docker run --rm caddy:2.10-alpine caddy hash-password --plaintext "$IR_BROWSER_GATE_PASSWORD")
cat > "$IR_ENV_FILE" <<ENV
IR_PUBLIC_HOST=ir.test
IR_PUBLIC_ORIGIN=https://ir.test:18443
IR_GATE_USER=$IR_BROWSER_GATE_USER
IR_GATE_HASH='$gateway_hash'
IR_DB_PASSWORD=$(openssl rand -hex 32)
IR_POSTGRES_ADMIN_PASSWORD=$(openssl rand -hex 32)
IR_TLS_DIRECTIVE='tls internal'
IR_HTTP_PORT=18080
IR_HTTPS_PORT=18443
ENV
compose=(docker compose --env-file "$IR_ENV_FILE" -f deploy/compose.yml)
cleanup() {
    status=$?
    if (( status != 0 )); then
        "${compose[@]}" ps || true
        "${compose[@]}" logs --no-color --tail=60 migrate api web gateway || true
    fi
    "${compose[@]}" down --volumes --remove-orphans || true
}
trap cleanup EXIT
"${compose[@]}" config -q
"${compose[@]}" up --build -d --wait --wait-timeout 180
"${compose[@]}" exec -T gateway cat /data/caddy/pki/authorities/local/root.crt > "$RUNNER_TEMP/ir-test-ca.crt"

export FOUNDATION_BASE_URL=https://ir.test:18443 IR_BROWSER_LOOPBACK_HOST=ir.test
export IR_SCREENSHOT_DIRECTORY="$RUNNER_TEMP/ir-screenshots"
export PHASE9_AXE_RESULT="$RUNNER_TEMP/ir-screenshots/accessibility.json"
export PHASE9_AXE_PATH="$PWD/frontend/node_modules/axe-core/axe.min.js"
curl_tls=(curl --silent --show-error --retry 5 --retry-connrefused --noproxy ir.test
    --resolve ir.test:18443:127.0.0.1 --cacert "$RUNNER_TEMP/ir-test-ca.crt")
[[ $(curl --silent --show-error --noproxy ir.test --resolve ir.test:18080:127.0.0.1 \
    -o /dev/null -w '%{http_code}' http://ir.test:18080/) = 308 ]]
"${curl_tls[@]}" --fail --output /dev/null "$FOUNDATION_BASE_URL/"
[[ $("${curl_tls[@]}" -o /dev/null -w '%{http_code}' "$FOUNDATION_BASE_URL/login") = 401 ]]
"${curl_tls[@]}" --fail -u "$IR_BROWSER_GATE_USER:$IR_BROWSER_GATE_PASSWORD" "$FOUNDATION_BASE_URL/api/health"
"${curl_tls[@]}" --fail -u "$IR_BROWSER_GATE_USER:$IR_BROWSER_GATE_PASSWORD" "$FOUNDATION_BASE_URL/api/ready"
[[ $("${curl_tls[@]}" -u "$IR_BROWSER_GATE_USER:$IR_BROWSER_GATE_PASSWORD" -o /dev/null -w '%{http_code}' \
    -H 'Origin: https://other.example' -H 'Content-Type: application/json' \
    --data '{}' "$FOUNDATION_BASE_URL/api/account/register") = 403 ]]
python docs/testing/public_demo_browser.py
python docs/testing/phase7_browser_acceptance.py

before=$("${compose[@]}" exec -T db psql -XAt -v ON_ERROR_STOP=1 -U postgres \
    -d invisible_revenue < deploy/verify-state.sql)
[[ "${before%%$'\n'*}" = a81a0f1d0002 ]]
bash deploy/backup.sh "$RUNNER_TEMP/ir-test.dump"
bash deploy/verify-restore.sh "$RUNNER_TEMP/ir-test.dump" "$before"
"${compose[@]}" down
"${compose[@]}" up -d --wait --wait-timeout 180
after=$("${compose[@]}" exec -T db psql -XAt -v ON_ERROR_STOP=1 -U postgres \
    -d invisible_revenue < deploy/verify-state.sql)
[[ "$after" = "$before" ]]
"${curl_tls[@]}" --fail -u "$IR_BROWSER_GATE_USER:$IR_BROWSER_GATE_PASSWORD" "$FOUNDATION_BASE_URL/api/ready"
