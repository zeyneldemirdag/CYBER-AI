$ErrorActionPreference = "Stop"

if (-not (Test-Path ".venv")) {
    python -m venv .venv
}

.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

Write-Host "Setup complete."
Write-Host "Next:"
Write-Host "  .\.venv\Scripts\python.exe src/run_sprint33_one_command_handoff.py --mode quick"
Write-Host "  .\.venv\Scripts\python.exe -m pytest"
