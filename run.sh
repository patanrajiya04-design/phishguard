#!/usr/bin/env bash
# One command: builds the frontend (first time only) and starts the app on http://127.0.0.1:8000
set -e
cd "$(dirname "$0")"

# Python 3.10 or newer is needed. Pick the first one found.
PY=$(for c in python3.13 python3.12 python3.11 python3.10 python3; do
  command -v "$c" >/dev/null && "$c" -c 'import sys; sys.exit(sys.version_info < (3, 10))' && { echo "$c"; break; }
done)
[ -n "$PY" ] || { echo "Python 3.10+ is required. Please install it first."; exit 1; }

[ -d .venv ] || "$PY" -m venv .venv
.venv/bin/pip install -q -r backend/requirements-dev.txt

if [ ! -d frontend/dist ]; then
  (cd frontend && npm install --no-audit --no-fund && npm run build)
fi

cd backend
exec ../.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port "${PORT:-8000}"
