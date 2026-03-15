#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

python -c "import langchain_core; print('langchain_core OK')"
python 00-QuickStart/main.py >/dev/null
echo "OK: module-00"
