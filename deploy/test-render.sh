#!/usr/bin/env bash
# Disposable PostgreSQL with a verified TLS chain emulates the hosted connection.
set -euo pipefail
umask 077
scratch=$(mktemp -d)
network=ir-card-free-test
api_image=ir-card-free:test
cleanup() {
    if [[ $? != 0 ]]; then
        docker logs ir-card-free-web --tail 50 2>&1 || true
    fi
    docker rm -f ir-card-free-web ir-card-free-db >/dev/null 2>&1 || true
    docker network rm "$network" >/dev/null 2>&1 || true
    rm -rf -- "$scratch"
}
trap cleanup EXIT
password=$(openssl rand -hex 24)
gateway_password=$(openssl rand -hex 24)
host=ep-fixture.us-east-1.aws.neon.tech
openssl req -new -x509 -nodes -keyout "$scratch/ca.key" -out "$scratch/ca.crt" \
    -subj /CN=Disposable-CI-CA -days 1 2>/dev/null
openssl req -new -nodes -keyout "$scratch/db.key" -out "$scratch/db.csr" \
    -subj "/CN=$host" 2>/dev/null
printf 'subjectAltName=DNS:%s\n' "$host" > "$scratch/extensions"
openssl x509 -req -in "$scratch/db.csr" -CA "$scratch/ca.crt" -CAkey "$scratch/ca.key" \
    -CAcreateserial -out "$scratch/db.crt" -days 1 -extfile "$scratch/extensions" 2>/dev/null
cat /etc/ssl/certs/ca-certificates.crt "$scratch/ca.crt" > "$scratch/trust.pem"
chmod 644 "$scratch/db.crt" "$scratch/trust.pem"

docker build -f deploy/Dockerfile.render -t "$api_image" .
runtime_security=(--cap-drop ALL --security-opt no-new-privileges:true)
docker run --rm "${runtime_security[@]}" --entrypoint python "$api_image" -c '
import os
import subprocess

assert os.geteuid() == 65534
assert "security.capability" not in os.listxattr("/usr/bin/caddy")
with open("/proc/self/status") as status:
    fields = dict((key, value.strip()) for key, value in (line.split(":", 1) for line in status))
assert int(fields["CapBnd"], 16) == 0
assert fields["NoNewPrivs"] == "1"
subprocess.run(["/usr/bin/caddy", "version"], check=True)
'
gateway_hash=$(docker run --rm "${runtime_security[@]}" --entrypoint caddy "$api_image" \
    hash-password --plaintext "$gateway_password")
docker network create "$network" >/dev/null
docker run -d --name ir-card-free-db --network "$network" --network-alias "$host" \
    -e POSTGRES_PASSWORD="$password" -e POSTGRES_DB=invisible_revenue \
    -v "$scratch/db.crt:/tmp/ir-db.crt:ro" -v "$scratch/db.key:/tmp/ir-db.key:ro" \
    --entrypoint bash postgres:16 -ec '
        install -m 600 -o postgres -g postgres /tmp/ir-db.key /tmp/db.key
        exec docker-entrypoint.sh postgres -c ssl=on -c ssl_cert_file=/tmp/ir-db.crt -c ssl_key_file=/tmp/db.key
    ' >/dev/null
for ((attempt=0; attempt<40; attempt++)); do
    if docker exec ir-card-free-db pg_isready -h 127.0.0.1 -U postgres -d invisible_revenue >/dev/null; then
        break
    fi
    sleep 1
done
url="postgresql+psycopg://postgres:$password@$host/invisible_revenue?sslmode=verify-full&channel_binding=require&sslrootcert=/etc/ssl/certs/ca-certificates.crt"
render_environment=(
    -e APP_ORIGIN=https://ir-ci.example.test -e RENDER_EXTERNAL_URL=https://ir-ci.example.test
    -e IR_GATE_USER=demo -e IR_GATE_HASH="$gateway_hash" -e "DATABASE_URL=$url"
)
# With the fixture CA absent, the real image must stop before starting any listener.
if docker run --rm "${runtime_security[@]}" --network "$network" "${render_environment[@]}" "$api_image" >"$scratch/tls-failure" 2>&1; then
    echo "Render startup unexpectedly trusted the disposable fixture certificate." >&2
    exit 1
fi
grep -Fx 'Render startup: Database TLS verification failed. Check the Neon endpoint hostname and trusted CA bundle.' "$scratch/tls-failure"
if grep -Fq -e "$password" -e "$host" -e "$gateway_hash" -e 'Traceback' "$scratch/tls-failure"; then
    echo "Render startup exposed private connection details." >&2
    exit 1
fi

docker run -d --name ir-card-free-web "${runtime_security[@]}" --memory 512m --network "$network" -p 127.0.0.1:18020:10000 \
    "${render_environment[@]}" -v "$scratch/trust.pem:/etc/ssl/certs/ca-certificates.crt:ro" "$api_image" >/dev/null
base=http://127.0.0.1:18020
for ((attempt=0; attempt<75; attempt++)); do
    if curl -fsS "$base/healthz" >/dev/null 2>&1 && curl -fsS "$base/" >/dev/null 2>&1; then
        break
    fi
    sleep 1
done
curl -fsS "$base/healthz"
curl -fsS "$base/" >/dev/null
curl -fsS "$base/demo" | grep -F 'Read-only synthetic data' >/dev/null
for method in POST PUT DELETE; do
    test "$(curl -s -X "$method" -o /dev/null -w '%{http_code}' "$base/demo/findings")" = 405
done
for path in /api/account/register /api/financial/1/imports /api/financial/1/overview; do
    test "$(curl -s -o /dev/null -w '%{http_code}' "$base$path")" = 401
done
test "$(curl -s -o /dev/null -w '%{http_code}' "$base/login")" = 401
auth=(-u "demo:$gateway_password")
curl -fsS "${auth[@]}" "$base/api/ready"
test "$(curl -s "${auth[@]}" -o /dev/null -w '%{http_code}' "$base/api/account/session")" = 401
test "$(curl -s "${auth[@]}" -o /dev/null -w '%{http_code}' -H 'Origin: https://wrong.example.test' \
    -H 'Content-Type: application/json' -d '{}' "$base/api/account/register")" = 403
curl -fsS "${auth[@]}" -o /dev/null -D "$scratch/headers" \
    -H 'Origin: https://ir-ci.example.test' -H 'Content-Type: application/json' \
    -d '{"email":"card-free@example.invalid","password":"disposable accepted password"}' "$base/api/account/register"
cookie=$(grep -iE '^set-cookie: __Host-ir_session=' "$scratch/headers")
for attribute in 'HttpOnly' 'SameSite=strict' 'Secure' 'Path=/'; do
    printf '%s\n' "$cookie" | grep -qiE ";[[:space:]]*$attribute([;[:space:]]|$)"
done
docker restart ir-card-free-web >/dev/null
curl -fsS --max-time 4 --retry 20 --retry-all-errors --retry-delay 1 "$base/healthz"
curl -fsS "${auth[@]}" -o /dev/null \
    -H 'Origin: https://ir-ci.example.test' -H 'Content-Type: application/json' \
    -d '{"email":"card-free@example.invalid","password":"disposable accepted password"}' "$base/api/account/login"
echo "Restricted non-root Render runtime, verified PostgreSQL TLS, migration, proxy, origin, cookie and restart checks passed."
