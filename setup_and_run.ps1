# setup_and_run.ps1
# Complete setup script for Revenue Forecasting System

Write-Host "=" -NoNewline -ForegroundColor Cyan
Write-Host ("=" * 59) -ForegroundColor Cyan
Write-Host "Revenue Forecasting System - Setup" -ForegroundColor Cyan
Write-Host ("=" * 60) -ForegroundColor Cyan

# Step 1: Delete corrupted model
Write-Host "`n[1/4] Cleaning up old files..." -ForegroundColor Yellow
if (Test-Path "revenue_forecast_model.pkl") {
    Remove-Item "revenue_forecast_model.pkl" -Force
    Write-Host "  ✓ Deleted corrupted model file" -ForegroundColor Green
} else {
    Write-Host "  ✓ No old model to clean" -ForegroundColor Green
}

# Step 2: Activate virtual environment
Write-Host "`n[2/4] Activating virtual environment..." -ForegroundColor Yellow
& .\.venv\Scripts\Activate.ps1
Write-Host "  ✓ Virtual environment activated" -ForegroundColor Green

# Step 3: Install dependencies
Write-Host "`n[3/4] Installing dependencies..." -ForegroundColor Yellow
Write-Host "  Installing Prophet and dependencies (this may take a few minutes)..." -ForegroundColor Gray
pip install --upgrade pip --quiet
pip install prophet pandas numpy joblib --quiet
pip install fastapi uvicorn[standard] python-multipart pydantic --quiet
Write-Host "  ✓ Dependencies installed" -ForegroundColor Green

# Step 4: Train model
Write-Host "`n[4/4] Training forecasting model..." -ForegroundColor Yellow
python train_forecast_model.py

Write-Host "`n" -NoNewline
Write-Host ("=" * 60) -ForegroundColor Cyan
Write-Host "Setup Complete!" -ForegroundColor Green
Write-Host ("=" * 60) -ForegroundColor Cyan
Write-Host "`nTo start the API server, run:" -ForegroundColor White
Write-Host "  python app.py" -ForegroundColor Cyan
Write-Host "`nOr with auto-reload:" -ForegroundColor White
Write-Host "  uvicorn app:app --reload" -ForegroundColor Cyan
Write-Host ""
