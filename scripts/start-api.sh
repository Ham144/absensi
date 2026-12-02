#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../apps/api"
# Cluster Debian: postgresql@14-main — bukan unit postgresql.service
if command -v pg_lsclusters >/dev/null 2>&1; then
  pg_lsclusters || true
fi
source .venv/bin/activate
exec uvicorn app.main:app --host 0.0.0.0 --port 8090 --reload
