#!/usr/bin/env sh
set -eu
python src/run_sprint33_one_command_handoff.py --mode quick
echo "Dashboard:"
echo "  python -m http.server 8000"
echo "  http://localhost:8000/web_demo/decision_router.html"
