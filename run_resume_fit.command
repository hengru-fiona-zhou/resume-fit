#!/bin/zsh

set -e

SCRIPT_DIR="${0:A:h}"
cd "$SCRIPT_DIR"

if [[ ! -x .venv/bin/python ]]; then
  python3 -m venv .venv
fi

if ! .venv/bin/python -c 'import anthropic, docx, pypdf, streamlit; from packaging.version import Version; assert Version(streamlit.__version__) >= Version("1.49")' >/dev/null 2>&1; then
  .venv/bin/python -m pip install -r requirements.txt
fi

.venv/bin/python -m streamlit run app.py --server.address=localhost
