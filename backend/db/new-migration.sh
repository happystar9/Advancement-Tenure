#!/bin/sh
# Creates backend/db/migrations/<UTC timestamp>_<name>.sql from the template CI expects.
# Usage: backend/db/new-migration.sh add_widget_color
set -eu

DB_DIR=$(cd "$(dirname "$0")" && pwd)
name="${1:-}"

if ! printf '%s' "$name" | grep -Eq '^[a-z0-9]+(_[a-z0-9]+)*$'; then
  echo "usage: $0 <snake_case_name>" >&2
  exit 1
fi

file="$DB_DIR/migrations/$(date -u +%Y%m%d%H%M%S)_${name}.sql"

cat > "$file" <<'SQL'
-- migrate:up
-- Runs while the oldest build still serving is live: keep it compatible
-- with that code (expand now, contract in a later release).
SET LOCAL lock_timeout = '5s';



-- migrate:down
SQL

echo "$file"
