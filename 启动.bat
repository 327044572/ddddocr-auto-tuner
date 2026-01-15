@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo ========================================
echo   Verification Code Tool Starting...
echo ========================================
echo.

python -c "import fastapi" 2>nul
if errorlevel 1 (
    echo Installing API dependencies...
    pip install fastapi uvicorn python-multipart jinja2 -q
    echo Done.
    echo.
)

echo Starting API service...
start /min python api_service.py
timeout /t 2 /nobreak >nul

echo Starting main program...
echo.
echo ========================================
echo   API: http://localhost:8000
echo   Docs: http://localhost:8000/docs
echo ========================================
echo.

python main.py

echo.
echo Main program closed.
echo API service may still be running.
echo.
pause
