@echo off
TITLE TruthLens AI - Setup Script
echo ========================================================
echo          TRUTHLENS AI - SETUP & CONFIGURATION
echo ========================================================
echo.

:: Check Python availability
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python 3 is not installed or not added to PATH.
    echo Please install Python 3.10+ from python.org and re-run setup.bat.
    pause
    exit /b 1
)

echo [1/4] Creating Python virtual environment (venv)...
if not exist "backend\venv" (
    python -m venv backend\venv
    echo Virtual environment created successfully.
) else (
    echo Virtual environment already exists.
)

echo [2/4] Activating virtual environment and upgrading pip...
call backend\venv\Scripts\activate
python -m pip install --upgrade pip

echo [3/4] Installing backend requirements from requirements.txt...
pip install -r backend\requirements.txt

echo [4/4] Training initial TF-IDF + Logistic Regression model...
python backend\train_model.py

echo.
echo ========================================================
echo               SETUP COMPLETED SUCCESSFULLY!
echo ========================================================
echo To start the Flask backend server, run: start_backend.bat
echo To load the Chrome extension:
echo 1. Open Google Chrome and go to chrome://extensions/
echo 2. Enable "Developer mode" in the top-right corner.
echo 3. Click "Load unpacked" and select the "extension" folder.
echo ========================================================
pause
