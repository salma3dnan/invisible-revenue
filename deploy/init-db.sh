#!/bin/sh
set -eu
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<'SQL'
\getenv app_password IR_DB_PASSWORD
CREATE ROLE ir_app LOGIN PASSWORD :'app_password';
ALTER DATABASE invisible_revenue OWNER TO ir_app;
SQL
