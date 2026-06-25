@echo off
setlocal
cd /d "%~dp0"

echo Starting Cyber TGNN AI web demo on http://localhost:8080 ...
start "Cyber TGNN AI Web Server" /min python -m http.server 8080
timeout /t 2 /nobreak >nul
start "" "http://localhost:8080/index.html"

echo Web demo opened. Keep the minimized server window running while using the site.
endlocal
