# Quick Start Guide

## 🚀 Quick Setup (Recommended)

Run this single command to set everything up:

```powershell
.\setup_and_run.ps1
```

This will:
1. ✓ Clean up corrupted files
2. ✓ Activate virtual environment  
3. ✓ Install all dependencies
4. ✓ Train the forecasting model

## 📝 Manual Setup (Alternative)

If you prefer to run commands manually:

### Step 1: Delete corrupted model
```powershell
Remove-Item revenue_forecast_model.pkl -Force -ErrorAction SilentlyContinue
```

### Step 2: Activate virtual environment
```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 3: Install dependencies
```powershell
pip install prophet pandas numpy joblib fastapi uvicorn[standard] python-multipart pydantic
```

### Step 4: Train the model
```powershell
python train_forecast_model.py
```

### Step 5: Run the API
```powershell
python app.py
```

Or with auto-reload:
```powershell
uvicorn app:app --reload
```

## 🌐 Access the API

Once running, visit:
- **API Documentation**: http://127.0.0.1:8000/docs
- **Health Check**: http://127.0.0.1:8000/
- **Forecast Endpoint**: http://127.0.0.1:8000/forecast?days=30

## 🐛 Troubleshooting

### Prophet stan_backend Error
If you get `AttributeError: 'Prophet' object has no attribute 'stan_backend'`:

```powershell
pip uninstall prophet -y
pip install prophet==1.1.1
```

### Dependency Conflicts
You're seeing conflicts because you're using the **global** Python environment. Always use the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

You should see `(.venv)` at the start of your prompt.

### Model Loading Error (KeyError: 239)
This means the model file is corrupted. Delete it and retrain:

```powershell
Remove-Item revenue_forecast_model.pkl -Force
python train_forecast_model.py
```

## 📊 API Usage Examples

### Get 30-day forecast
```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/forecast?days=30" -Method GET
```

### Get 90-day forecast
```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/forecast?days=90" -Method GET
```

## 📁 Project Structure

```
odoofinal/
├── app.py                      # FastAPI application
├── train_forecast_model.py     # Model training script
├── revenue_history.csv         # Historical data
├── revenue_forecast_model.pkl  # Trained model (generated)
├── requirements.txt            # Python dependencies
├── setup_and_run.ps1          # Automated setup script
└── .venv/                     # Virtual environment
```
