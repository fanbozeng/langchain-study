#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

python -c "import fastapi, uvicorn; print('fastapi/uvicorn OK')" >/dev/null
echo "OK: module-07 (deps)"
