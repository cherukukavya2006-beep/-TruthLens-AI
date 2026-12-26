@echo off
TITLE TruthLens AI - Backend Server
echo ========================================================
echo          STARTING TRUTHLENS AI FLASK BACKEND
echo ========================================================
echo.

if not exist "backend\venv" (
    echo [ERROR] Virtual environment not found! Please run setup.bat first.
    pause
    exit /b 1
)

call backend\venv\Scripts\activate
echo Starting Flask API on http://127.0.0.1:5000 ...
python backend\app.py
pause
