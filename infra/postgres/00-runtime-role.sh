#!/bin/sh
set -eu

psql -X --no-password -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<'SQL'
\getenv runtime_role VDKY_RUNTIME_ROLE
\getenv runtime_password VDKY_RUNTIME_PASSWORD
SELECT format('CREATE ROLE %I LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE PASSWORD %L', :'runtime_role', :'runtime_password') \gexec
SQL
