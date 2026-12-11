# Local database only

The only database that may ever be written to by hand is the `postgres` service started by `docker compose up`.

## Writes

- Never run `INSERT`, `UPDATE`, `DELETE`, `TRUNCATE`, `DROP`, `ALTER`, or `CREATE` against any database other than the compose `postgres` service
- Never point `DB_HOST`, `DB_PORT`, or `DB_NAME` at a shared, school-hosted, or remote database
- Do not add connection strings, hostnames, or credentials for any other database to code, config, or docs
- Run ad-hoc SQL only through the compose container (e.g. `docker compose exec postgres psql ...`)
- `backend/db/dump-schema.sh` may create, write and remove its own throwaway Postgres container

## Deployed databases

- The dev and prod databases are written only by the migration Job that runs `backend/db/migrate.sh` on deploy
- Never run `migrate.sh`, `dbmate`, or SQL against them by hand

## Banner (Oracle)

- Never write to the Oracle (Banner) database. It is a read-only source: only `SELECT` from it
- Never write, insert, update, or delete anything in Banner, and never add code that does

## Tests

- Backend tests use mocks or the compose `postgres` service, never a shared database
- Tests must never connect to Banner or any other external database

## Schema and data

- Schema changes are new migrations in `backend/db/migrations/`; sample data goes in `backend/db/seed.sql`
- Apply changes with `docker compose up`, which runs pending migrations without dropping the volume
- Never run seed scripts against any other database

## When unsure

- If it is unclear which database a command or connection will hit, stop and ask before running it
- Do not read `.env` to find out; ask the user to check it locally
