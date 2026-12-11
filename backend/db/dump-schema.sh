#!/bin/sh
# Regenerates backend/schema.sql by applying every migration to a throwaway
# Postgres container. Needs only docker.
set -eu

DB_DIR=$(cd "$(dirname "$0")" && pwd)
image="facultyreview-migrate:dump-schema"
container="facultyreview-dump-schema-$$"

docker build -q -t "$image" "$DB_DIR" >/dev/null

trap 'docker rm -f "$container" >/dev/null 2>&1 || true' EXIT

docker run -d --name "$container" \
  -e POSTGRES_DB=facultyreview \
  -e POSTGRES_USER=facultyreview \
  -e POSTGRES_PASSWORD=dump-schema \
  "$image" docker-entrypoint.sh postgres >/dev/null

docker exec \
  -e DB_HOST=127.0.0.1 \
  -e DB_NAME=facultyreview \
  -e DB_USER=facultyreview \
  -e DB_PASSWORD=dump-schema \
  "$container" sh /app/db/migrate.sh >/dev/null

docker exec "$container" \
  pg_dump --schema-only --no-owner --no-privileges -U facultyreview facultyreview \
  | sh "$DB_DIR/normalize-dump.sh" > "$DB_DIR/../schema.sql"

echo "wrote backend/schema.sql"
