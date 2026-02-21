#!/bin/bash
# Quick start script for macOS/Linux
# This script sets up and runs the Image Captioning Application

echo ""
echo "============================================================"
echo "  Image Captioning Application - Quick Start (macOS/Linux)"
echo "============================================================"
echo ""

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "[1/3] Creating virtual environment..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "ERROR: Failed to create virtual environment"
        exit 1
    fi
    echo "Virtual environment created successfully."
else
    echo "[1/3] Virtual environment already exists."
fi

echo ""
echo "[2/3] Activating virtual environment..."
source venv/bin/activate

echo ""
echo "[3/3] Installing dependencies..."
pip install --upgrade pip > /dev/null 2>&1
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "ERROR: Failed to install dependencies"
    exit 1
fi

echo ""
echo "============================================================"
echo "  ✅ Setup Complete!"
echo "============================================================"
echo ""
echo "To run the application:"
echo ""
echo "Terminal 1 - Start Backend API:"
echo "  python backend/main.py"
echo ""
echo "Terminal 2 - Start Frontend (new terminal, activate venv first):"
echo "  source venv/bin/activate"
echo "  streamlit run frontend/app.py"
echo ""
echo "Then open browser to: http://localhost:8501"
echo ""
echo "============================================================"
echo ""
