@echo off
REM Simple setup script for Revenue Forecasting System

echo ============================================================
echo Revenue Forecasting System - Quick Setup
echo ============================================================
echo.

echo [1/4] Cleaning up old files...
if exist revenue_forecast_model.pkl (
    del /F revenue_forecast_model.pkl
    echo   [OK] Deleted corrupted model file
) else (
    echo   [OK] No old model to clean
)
echo.

echo [2/4] Activating virtual environment...
call .venv\Scripts\activate.bat
echo   [OK] Virtual environment activated
echo.

echo [3/4] Installing dependencies...
echo   Installing Prophet and dependencies (this may take a few minutes)...
pip install --quiet --upgrade pip
pip install --quiet prophet pandas numpy joblib
pip install --quiet fastapi uvicorn[standard] python-multipart pydantic
echo   [OK] Dependencies installed
echo.

echo [4/4] Training forecasting model...
python train_forecast_model.py
echo.

echo ============================================================
echo Setup Complete!
echo ============================================================
echo.
echo To start the API server, run:
echo   python app.py
echo.
echo Or with auto-reload:
echo   uvicorn app:app --reload
echo.
pause
