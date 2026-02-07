# app.py - FastAPI Revenue Forecasting API

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from contextlib import asynccontextmanager
import pandas as pd
import joblib
from datetime import datetime
import os

# ----------------------------
# Global model variable
# ----------------------------
model = None

# ----------------------------
# Lifespan context manager
# ----------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Load model
    global model
    model_path = "revenue_forecast_model.pkl"
    if os.path.exists(model_path):
        try:
            model = joblib.load(model_path)
            print("✅ Revenue forecasting model loaded successfully!")
        except Exception as e:
            print(f"⚠️  Warning: Failed to load model: {e}")
            print("   Please retrain the model using: python train_forecast_model.py")
    else:
        print("⚠️  Warning: Model file not found. Please train the model first using train_forecast_model.py")
    
    yield  # Application runs here
    
    # Shutdown: Cleanup (if needed)
    print("👋 Shutting down...")

# ----------------------------
# Initialize FastAPI with lifespan
# ----------------------------
app = FastAPI(
    title="Revenue Forecasting API",
    description="SaaS Revenue Forecasting System using Prophet",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ----------------------------
# Response Models
# ----------------------------
class PredictionPoint(BaseModel):
    date: str
    value: float

class ConfidenceInterval(BaseModel):
    lower: List[float]
    upper: List[float]

class ForecastResponse(BaseModel):
    forecast_horizon_days: int
    predicted_revenue: List[PredictionPoint]
    confidence_interval: ConfidenceInterval
    trend_summary: str
    total_predicted_revenue: float
    average_daily_revenue: float

# ----------------------------
# Utility Functions
# ----------------------------
def generate_trend_summary(forecast_df):
    """Generate human-readable trend summary"""
    start = forecast_df["yhat"].iloc[0]
    end = forecast_df["yhat"].iloc[-1]
    
    if end > start * 1.05:
        return "📈 Revenue is projected to grow steadily over the forecast period."
    elif end < start * 0.95:
        return "📉 Revenue is projected to decline, indicating increased churn or reduced renewals."
    else:
        return "➡️ Revenue is expected to remain stable with minor fluctuations."

# ----------------------------
# API Endpoints
# ----------------------------
@app.get("/", tags=["Health"])
async def root():
    """Health check endpoint"""
    return {
        "status": "running",
        "service": "Revenue Forecasting API",
        "model_loaded": model is not None,
        "message": "Visit /docs for API documentation"
    }

@app.get("/forecast", response_model=ForecastResponse, tags=["Forecasting"])
async def forecast(
    days: int = Query(
        default=30,
        description="Number of days to forecast (30, 60, or 90)",
        ge=1,
        le=365
    )
):
    """
    Generate revenue forecast for specified number of days
    
    - **days**: Number of days to forecast (recommended: 30, 60, or 90)
    
    Returns predicted revenue with confidence intervals and trend analysis
    """
    try:
        if model is None:
            raise HTTPException(
                status_code=503,
                detail="Model not loaded. Please train the model first using train_forecast_model.py"
            )
        
        # Validate days parameter
        if days not in [30, 60, 90]:
            print(f"⚠️  Warning: {days} days requested. Recommended values are 30, 60, or 90.")
        
        # Create future dataframe
        future = model.make_future_dataframe(periods=days)
        forecast_data = model.predict(future)
        
        # Take only future rows
        forecast_future = forecast_data.tail(days)
        
        # Calculate metrics
        total_revenue = forecast_future["yhat"].sum()
        avg_daily_revenue = forecast_future["yhat"].mean()
        
        # Build response
        response = ForecastResponse(
            forecast_horizon_days=days,
            predicted_revenue=[
                PredictionPoint(
                    date=row["ds"].strftime("%Y-%m-%d"),
                    value=round(row["yhat"], 2)
                )
                for _, row in forecast_future.iterrows()
            ],
            confidence_interval=ConfidenceInterval(
                lower=[round(v, 2) for v in forecast_future["yhat_lower"].tolist()],
                upper=[round(v, 2) for v in forecast_future["yhat_upper"].tolist()]
            ),
            trend_summary=generate_trend_summary(forecast_future),
            total_predicted_revenue=round(total_revenue, 2),
            average_daily_revenue=round(avg_daily_revenue, 2)
        )
        
        return response
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Forecast error: {str(e)}")

@app.get("/model-info", tags=["Model"])
async def model_info():
    """Get information about the loaded forecasting model"""
    if model is None:
        raise HTTPException(
            status_code=503,
            detail="Model not loaded"
        )
    
    return {
        "model_type": "Prophet",
        "seasonality": {
            "daily": False,
            "weekly": True,
            "yearly": True
        },
        "interval_width": 0.8,
        "status": "ready"
    }

# ----------------------------
# Run with: uvicorn app:app --reload
# ----------------------------
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
