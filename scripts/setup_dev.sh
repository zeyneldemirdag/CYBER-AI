#!/usr/bin/env sh
set -eu

if [ ! -d ".venv" ]; then
  python -m venv .venv
fi

./.venv/bin/python -m pip install --upgrade pip
./.venv/bin/python -m pip install -r requirements.txt

echo "Setup complete."
echo "Next:"
echo "  ./.venv/bin/python src/run_sprint33_one_command_handoff.py --mode quick"
echo "  ./.venv/bin/python -m pytest"
