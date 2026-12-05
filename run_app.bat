@echo off
title InternMetric - Academic City University
cd /d "%~dp0"

echo ========================================================
echo   Starting InternMetric (http://127.0.0.1:8050)
echo   Keep this window open while using the app.
echo   Press Ctrl+C to stop the server.
echo ========================================================
echo.

REM Open the web portal in your default browser after a brief delay
start "" cmd /c "timeout /t 2 /nobreak >nul && start http://127.0.0.1:8050"

if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" app.py
) else (
    echo [Note] .venv not found, using system Python...
    python app.py
)

echo.
echo Server stopped.
pause
