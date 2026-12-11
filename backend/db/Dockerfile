# Local only: Postgres client tools plus the dbmate binary. The db_init compose
# service bind-mounts backend/db over /app/db and runs local-init.sh, and
# dump-schema.sh applies the copied-in migrations to a throwaway database.
# Deploys run migrate.sh from the API image's /app/db with the upstream dbmate image.
FROM amacneil/dbmate:2.36.0@sha256:520c740c6e0ad73fde2cd1ea7e2b779aaf789d22aca8858f87a478e7094535fb AS dbmate

FROM postgres:17-alpine@sha256:266d3c257594e195b309ae9d1805e54c788f1d7b375f56bf6c367aac6c917e7b

COPY --from=dbmate /usr/local/bin/dbmate /usr/local/bin/dbmate

WORKDIR /app/db

COPY . /app/db
