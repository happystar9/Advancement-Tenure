#!/bin/sh
# Applies pending migrations to the database named by DB_HOST, DB_PORT, DB_NAME,
# DB_USER and DB_PASSWORD. The one entrypoint for deploys, local dev and CI.
set -eu

DB_DIR=$(cd "$(dirname "$0")" && pwd)
. "$DB_DIR/connection.sh"

dbmate --wait --wait-timeout 2m wait

if ! dbmate migrate --strict; then
  echo "migrate.sh: a migration FAILED and was rolled back. Later migrations did not run." >&2
  echo "migrate.sh: dbmate prints 'Applied' even for a file that then rolled back; trust the status below." >&2
  dbmate status || true
  exit 1
fi

dbmate status
