#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

PYTHON_BIN="${PYTHON_BIN:-python3}"
VENV_DIR="${VENV_DIR:-.venv}"

if ! command -v "$PYTHON_BIN" >/dev/null 2>&1; then
  echo "ERROR: 未找到 $PYTHON_BIN，请先安装 Python 3.10+"
  exit 1
fi

if [ ! -d "$VENV_DIR" ]; then
  "$PYTHON_BIN" -m venv "$VENV_DIR"
fi

source "$VENV_DIR/bin/activate"
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

python -m ipykernel install --user --name langchainorgraph-learn --display-name "LangChain/LangGraph Learn"

echo ""
echo "OK: 环境就绪"
echo "1) 运行模块示例：python 01-LangChain-Core/main.py"
echo "2) 启动 Notebook：jupyter notebook"
