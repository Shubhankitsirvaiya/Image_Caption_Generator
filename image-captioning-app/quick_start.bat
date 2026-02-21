@echo off
REM Quick start script for Windows
REM This script sets up and runs the Image Captioning Application

echo.
echo ============================================================
echo  Image Captioning Application - Quick Start (Windows)
echo ============================================================
echo.

REM Check if venv exists
if not exist "venv\" (
    echo [1/3] Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo ERROR: Failed to create virtual environment
        pause
        exit /b 1
    )
    echo Virtual environment created successfully.
) else (
    echo [1/3] Virtual environment already exists.
)

echo.
echo [2/3] Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo [3/3] Installing dependencies...
pip install --upgrade pip > nul 2>&1
pip install -r requirements.txt

if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo.
echo ============================================================
echo  ✅ Setup Complete!
echo ============================================================
echo.
echo To run the application:
echo.
echo Terminal 1 - Start Backend API:
echo   python backend/main.py
echo.
echo Terminal 2 - Start Frontend (new terminal, activate venv first):
echo   streamlit run frontend/app.py
echo.
echo Then open browser to: http://localhost:8501
echo.
echo ============================================================
echo.
pause
