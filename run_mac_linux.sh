#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
echo "Start research: python -m streamlit run app.py --server.address 127.0.0.1"
echo "Start LMS: python -m uvicorn lms.main:app --host 127.0.0.1 --port 8000"
echo "First admin: python scripts/create_admin.py"
