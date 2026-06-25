$ErrorActionPreference = "Stop"
python src/run_sprint33_one_command_handoff.py --mode quick
Write-Host "Dashboard:"
Write-Host "  python -m http.server 8000"
Write-Host "  http://localhost:8000/web_demo/decision_router.html"
