# ---- Development (docker compose): public base, --reload, source mounted over /app ----
FROM python:3.11-slim AS development

# Oracle Instant Client for the admin Banner sync. Banner requires native network
# encryption (AES256, SHA512), which python-oracledb only supports in thick mode.
ARG INSTANT_CLIENT_URL=https://download.oracle.com/otn_software/linux/instantclient/2390000/instantclient-basiclite-linux.x64-23.9.0.25.07.zip

ADD ${INSTANT_CLIENT_URL} /tmp/instantclient.zip

RUN apt-get update \
    && apt-get install -y --no-install-recommends libaio1t64 unzip \
    && ln -sf /usr/lib/x86_64-linux-gnu/libaio.so.1t64 /usr/lib/x86_64-linux-gnu/libaio.so.1 \
    && mkdir -p /opt/oracle \
    && unzip -q /tmp/instantclient.zip -d /opt/oracle \
    && mv /opt/oracle/instantclient_* /opt/oracle/instantclient \
    && echo /opt/oracle/instantclient > /etc/ld.so.conf.d/oracle-instantclient.conf \
    && ldconfig \
    && apt-get purge -y unzip \
    && rm -rf /var/lib/apt/lists/* /tmp/instantclient.zip

WORKDIR /app

COPY requirements-dev-lock.txt ./
# Dev tools too, so `docker compose exec backend python -m pytest` can reach the compose Postgres.
RUN --mount=type=cache,target=/root/.cache/pip pip install --require-hashes -r requirements-dev-lock.txt

COPY . .

ENV PORT=3000

EXPOSE 3000

CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT} --reload --reload-dir app"]

# ---- Build stage (k8s image): shared snow-fastapi-builder (python3.11 + devel + gcc + uv) ----
# The shared Snow images live on the internal registry, so docker compose never
# builds these stages; it targets `development` above.
FROM dockerrepo.snow.edu:5000/snow-fastapi-builder:9@sha256:f6c9e7a360e7175dccedc65bf0320cf527c994fc0debf2f0030ad4927bbf08c2 AS builder

WORKDIR /app

COPY requirements-lock.txt .
RUN uv venv --python python3.11 /app/.venv \
    && uv pip install --no-cache --require-hashes --python /app/.venv/bin/python -r requirements-lock.txt

COPY app app
COPY oracle oracle
# The deploy's migration Job copies /app/db out of this image.
COPY db db
# Seed data and its loader are local-only (docker compose db_init); keep them out of the k8s image.
RUN rm -f db/seed.sql db/local-init.sh

# ---- Runtime stage (k8s image): shared snow-fastapi-oracle (python3.11 + Instant Client 21.3) ----
FROM dockerrepo.snow.edu:5000/snow-fastapi-oracle:9@sha256:5500b0d30399c90313b7bb6e5339493243960b8d9b50d1acf81045b6101f1af7 AS production

# WORKDIR before the COPY so it creates /app as a real layer; an empty WORKDIR
# layer breaks syft's registry source when the image is SBOM-scanned.
WORKDIR /app

COPY --from=builder /app /app

EXPOSE 3000

# --timeout-graceful-shutdown caps the wait for in-flight requests on SIGTERM so
# a rollout does not stall until the kubelet force-kills the pod.
CMD ["/app/.venv/bin/python", "-m", "uvicorn", "app.main:app", "--proxy-headers", "--host", "0.0.0.0", "--port", "3000", "--timeout-graceful-shutdown", "10"]
