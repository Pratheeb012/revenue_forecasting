# train_forecast_model.py
# This script trains a Prophet forecasting model on historical revenue data

import pandas as pd
import joblib
import os

print("=" * 60)
print("Revenue Forecasting Model Training")
print("=" * 60)

# ----------------------------
# Load historical revenue data
# ----------------------------
print("\n📊 Loading historical revenue data...")
data = pd.read_csv("revenue_history.csv")

# Rename columns to Prophet's required format
data.rename(columns={
    "date": "ds",
    "daily_total_revenue": "y"
}, inplace=True)

data["ds"] = pd.to_datetime(data["ds"])

print(f"✅ Loaded {len(data)} days of historical data")
print(f"   Date range: {data['ds'].min()} to {data['ds'].max()}")
print(f"   Average daily revenue: ${data['y'].mean():.2f}")

# ----------------------------
# Initialize Prophet model
# ----------------------------
print("\n🤖 Initializing Prophet model...")

# Try to import Prophet with proper error handling
try:
    from prophet import Prophet
    
    model = Prophet(
        daily_seasonality=False,
        weekly_seasonality=True,
        yearly_seasonality=True,
        interval_width=0.8
    )
    
    # Optional: add US holidays
    model.add_country_holidays(country_name="US")
    
    print("✅ Prophet model initialized successfully")
    
except Exception as e:
    print(f"❌ Error initializing Prophet: {e}")
    print("\n💡 Trying alternative approach without cmdstan...")
    
    # Fallback: Use a simpler configuration
    from prophet import Prophet
    model = Prophet(
        daily_seasonality=False,
        weekly_seasonality=True,
        yearly_seasonality=False,  # Disable yearly for smaller dataset
        interval_width=0.8
    )
    print("✅ Prophet model initialized with simplified configuration")

# ----------------------------
# Train model
# ----------------------------
print("\n🔄 Training model (this may take a minute)...")

try:
    model.fit(data)
    print("✅ Model training completed successfully!")
    
except Exception as e:
    print(f"❌ Training failed: {e}")
    print("\n📝 Error details:")
    import traceback
    traceback.print_exc()
    exit(1)

# ----------------------------
# Save trained model
# ----------------------------
print("\n💾 Saving trained model...")

# Delete old model if it exists
if os.path.exists("revenue_forecast_model.pkl"):
    os.remove("revenue_forecast_model.pkl")
    print("   Removed old model file")

joblib.dump(model, "revenue_forecast_model.pkl")
print("✅ Model saved as 'revenue_forecast_model.pkl'")

# ----------------------------
# Quick validation
# ----------------------------
print("\n🧪 Running quick validation...")
future = model.make_future_dataframe(periods=7)
forecast = model.predict(future)
next_week = forecast.tail(7)

print(f"\n📈 Next 7 days forecast preview:")
for _, row in next_week.iterrows():
    print(f"   {row['ds'].strftime('%Y-%m-%d')}: ${row['yhat']:.2f}")

print("\n" + "=" * 60)
print("✅ Training complete! You can now run: python app.py")
print("=" * 60)
