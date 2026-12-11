# Sourced by the other scripts. Maps the app's DB_* settings to the PG* variables
# psql and dbmate read, so the password never appears in a URL or a log.

export PGHOST="$DB_HOST"
export PGPORT="${DB_PORT:-5432}"
export PGDATABASE="$DB_NAME"
export PGUSER="$DB_USER"
export PGPASSWORD="$DB_PASSWORD"
export DATABASE_URL="postgres://${PGHOST}:${PGPORT}/${PGDATABASE}?sslmode=disable"

export DBMATE_MIGRATIONS_DIR="$DB_DIR/migrations"
export DBMATE_NO_DUMP_SCHEMA=true

run_psql() {
  psql -X -q -v ON_ERROR_STOP=1 "$@"
}
