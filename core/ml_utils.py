import joblib
import pandas as pd
import os
from django.conf import settings

# Paths to models
MODEL_DIR = os.path.join(settings.BASE_DIR, 'ml_models')
CROP_MODEL_PATH = os.path.join(MODEL_DIR, 'crop_model.pkl')
YIELD_MODEL_PATH = os.path.join(MODEL_DIR, 'yield_model.pkl')
YIELD_ENCODER_PATH = os.path.join(MODEL_DIR, 'yield_label_encoder.pkl')

MARKET_HISTORY_PATH = os.path.join(settings.BASE_DIR, 'ml_training', 'datasets', 'market_history.csv')
SEED_RATES_PATH = os.path.join(settings.BASE_DIR, 'ml_training', 'datasets', 'seed_rates.csv')

# Load models and data
try:
    crop_model = joblib.load(CROP_MODEL_PATH)
    yield_model = joblib.load(YIELD_MODEL_PATH)
    yield_encoder = joblib.load(YIELD_ENCODER_PATH)
    
    market_history_df = pd.read_csv(MARKET_HISTORY_PATH)
    seed_rates_df = pd.read_csv(SEED_RATES_PATH)
except Exception as e:
    print(f"Error loading models or datasets: {e}")
    crop_model = None
    yield_model = None
    yield_encoder = None
    market_history_df = None
    seed_rates_df = None

def get_all_crops():
    if seed_rates_df is not None:
        return sorted([c.strip() for c in seed_rates_df['Crop'].unique() if isinstance(c, str)])
    return []

def predict_top_crops(n, p, k, temp, humidity, ph, rainfall, top_n=3):
    if not crop_model:
        return []
    
    input_data = pd.DataFrame(
        [[n, p, k, temp, humidity, ph, rainfall]],
        columns=['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']
    )
    probs = crop_model.predict_proba(input_data)[0]
    
    # Get top N classes
    class_indices = probs.argsort()[-top_n:][::-1]
    classes = crop_model.classes_
    
    top_crops = []
    for idx in class_indices:
        top_crops.append(classes[idx])
        
    return top_crops

def predict_yield(crop, n, p, k, temp, rain):
    if not yield_model or not yield_encoder:
        return 0.0
    
    try:
        if crop not in yield_encoder.classes_:
            return 2.0 
            
        crop_encoded = yield_encoder.transform([crop])[0]
        input_data = pd.DataFrame(
            [[crop_encoded, n, p, k, temp, rain]],
            columns=['Crop', 'N', 'P', 'K', 'Temperature', 'Rainfall']
        )
        predicted_yield = yield_model.predict(input_data)[0]
        return max(0.2, predicted_yield) # Min baseline yield
    except Exception as e:
        print(f"Yield prediction error: {e}")
        return 0.0

def get_seasonal_market_estimate(crop, harvest_month):
    """
    Returns (avg_price, demand_level) for a crop in a specific month
    by averaging historical data across all years.
    """
    if market_history_df is None:
        return 0.0, 'Unknown'
    
    # Filter by crop (case-insensitive) and month
    mask = (market_history_df['Crop'].str.lower() == crop.strip().lower()) & \
           (market_history_df['Month'] == harvest_month)
    
    subset = market_history_df[mask]
    if subset.empty:
        return 0.0, 'Unknown'
    
    avg_price = subset['Price_Per_Ton'].mean()
    # Most frequent demand level
    demand = subset['Demand_Level'].mode()[0] if not subset['Demand_Level'].mode().empty else 'Medium'
    
    return round(avg_price, 2), demand

def get_seed_details(crop):
    """
    Returns (rate_per_acre, unit, price_per_unit, is_approx)
    """
    if seed_rates_df is None:
        return 20.0, 'kg', 50.0, True
    
    mask = seed_rates_df['Crop'].str.lower() == crop.strip().lower()
    row = seed_rates_df[mask]
    
    if not row.empty:
        return (
            float(row.iloc[0]['Seed_Rate_Per_Acre']),
            row.iloc[0]['Seed_Unit'],
            float(row.iloc[0]['Seed_Price_Per_Unit']),
            False
        )
    
    # Generic Fallback
    return 20.0, 'unit', 50.0, True

def get_seed_cost(crop):
    """Legacy compatibility: returns total seed cost per acre."""
    rate, _, price, _ = get_seed_details(crop)
    return rate * price

def get_advisory(crop):
    # Simple dictionary based advisory
    advisory = {
        'Rice': "Requires flooded fields. Monitor water levels.",
        'Maize': "Ensure good drainage. Watch for stem borer.",
        'Wheat': "Cold weather crop. Needs timely irrigation.",
        'Cotton': "Sensitive to pests (bollworm). Check leaves regularly.",
        'Sugarcane': "Long duration crop. High water requirement.",
    }
    return advisory.get(crop, "Ensure balanced nutrition and timely irrigation. Monitor for local pests.")
