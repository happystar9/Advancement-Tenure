# Dev Environment

## Docker

- The entire dev environment must start with a single command: `docker compose up`
- If any part of the environment requires additional steps or separate commands outside of that, the setup is non-compliant and loses 50% of merit money

## Database Migrations

- The schema is a folder of dbmate migrations in `backend/db/migrations/`. `backend/schema.sql` is generated from them and never edited by hand
- A schema change is a new file from `backend/db/new-migration.sh <snake_case_name>`, then `backend/db/dump-schema.sh` to regenerate `backend/schema.sql`. Commit both together
- Never edit or delete a migration that is on main; fix forward with a new file. The only exception is listed in `backend/db/never-applied.txt`
- The dev database keeps its data and runs each migration while the previous build is still serving: add nullable columns and backfill now, drop or tighten in a later release
- Reference rows every environment needs go in a migration. Sample data goes in `backend/db/seed.sql`, which only loads into an empty local database
- `docker compose up` applies pending migrations through the `db_init` service. Do not drop volumes to apply a schema change

## Data

- write no mock data into the frontend or backend it should all come from the SQL and postgres when getting run
