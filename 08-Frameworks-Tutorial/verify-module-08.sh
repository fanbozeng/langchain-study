#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

python 08-Frameworks-Tutorial/langchain_demo.py >/dev/null
python 08-Frameworks-Tutorial/langgraph_demo.py >/dev/null
python 08-Frameworks-Tutorial/tests_smoke.py >/dev/null
echo "OK: module-08"
