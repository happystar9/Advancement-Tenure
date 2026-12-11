#!/bin/sh
# Regenerates the hashed lock files from requirements.txt and requirements-dev.txt.
# Run after changing either input file, and commit the inputs and locks together.
# Usage: backend/scripts/lock-requirements.sh
set -eu

BACKEND_DIR=$(cd "$(dirname "$0")/.." && pwd)
cd "$BACKEND_DIR"

uv pip compile requirements.txt \
  --universal --python-version 3.11 --generate-hashes \
  --output-file requirements-lock.txt

# Constrained by the runtime lock so dev and prod share the same versions.
uv pip compile requirements-dev.txt \
  --universal --python-version 3.11 --generate-hashes \
  --constraint requirements-lock.txt \
  --output-file requirements-dev-lock.txt
