#!/bin/sh
# Local only, run by the db_init compose service: resets a volume made before
# migrations, applies pending migrations, then loads seed.sql when the database
# has no faculty yet.
set -eu

DB_DIR=$(cd "$(dirname "$0")" && pwd)
. "$DB_DIR/connection.sh"

# A volume from the old schema.sql/init.sql setup has tables but no
# schema_migrations, so the baseline would fail on its first CREATE TABLE. It
# only ever held seed data, which the old workflow dropped on every schema change,
# so reset it once here instead of asking for `docker compose down -v`.
state=$(run_psql -tA -c "
  SELECT CASE
    WHEN to_regclass('public.schema_migrations') IS NOT NULL THEN 'managed'
    WHEN to_regclass('public.role') IS NULL THEN 'empty'
    ELSE 'pre-migrations'
  END")

if [ "$state" = "pre-migrations" ]; then
  echo "local-init.sh: this volume predates migrations; resetting the local database once"
  run_psql -c "DROP SCHEMA public CASCADE" -c "CREATE SCHEMA public"
fi

sh "$DB_DIR/migrate.sh"

has_faculty=$(run_psql -tA -c "SELECT EXISTS (SELECT 1 FROM faculty)")

if [ "$has_faculty" = "f" ]; then
  echo "local-init.sh: empty database, loading seed.sql"
  run_psql --single-transaction -f "$DB_DIR/seed.sql"
fi
