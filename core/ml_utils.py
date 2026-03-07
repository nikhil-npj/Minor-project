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

# Crop Soil Signatures (Mean values from training dataset)
# Used to ensure crops are recommended if Soil NPK/pH matches, even if weather is borderline.
SOIL_PROFILES = {
  "Arecanut": {"N": 60.8, "P": 47.9, "K": 48.7, "ph": 6.5},
  "Ash gourd": {"N": 58.0, "P": 49.4, "K": 49.7, "ph": 6.5},
  "Banana": {"N": 60.0, "P": 49.0, "K": 50.5, "ph": 6.5},
  "Bitter gourd": {"N": 61.3, "P": 48.9, "K": 49.4, "ph": 6.5},
  "Black Pepper": {"N": 56.8, "P": 46.6, "K": 50.3, "ph": 5.4},
  "Black gram": {"N": 62.1, "P": 49.9, "K": 48.6, "ph": 6.5},
  "Brinjal": {"N": 58.2, "P": 50.5, "K": 49.1, "ph": 6.5},
  "Cardamom": {"N": 61.6, "P": 46.3, "K": 48.1, "ph": 5.5},
  "Chilli": {"N": 59.3, "P": 52.2, "K": 49.5, "ph": 6.6},
  "Cinnamon": {"N": 59.4, "P": 52.0, "K": 50.4, "ph": 6.5},
  "Clove": {"N": 61.7, "P": 50.7, "K": 49.4, "ph": 6.6},
  "Cocoa": {"N": 56.8, "P": 50.6, "K": 49.3, "ph": 6.6},
  "Coconut": {"N": 56.8, "P": 49.6, "K": 114.7, "ph": 6.8},
  "Coffee": {"N": 61.4, "P": 49.0, "K": 47.8, "ph": 5.5},
  "Cowpea": {"N": 61.1, "P": 50.4, "K": 49.5, "ph": 6.5},
  "Cucumber": {"N": 61.0, "P": 48.8, "K": 51.0, "ph": 6.5},
  "Custard Apple": {"N": 58.8, "P": 50.8, "K": 49.9, "ph": 6.6},
  "Ginger": {"N": 75.6, "P": 50.1, "K": 99.9, "ph": 6.0},
  "Green gram": {"N": 60.5, "P": 49.6, "K": 51.4, "ph": 6.5},
  "Guava": {"N": 59.6, "P": 49.4, "K": 51.8, "ph": 6.6},
  "Jackfruit": {"N": 58.9, "P": 51.1, "K": 49.0, "ph": 6.5},
  "Maize": {"N": 57.5, "P": 52.2, "K": 50.6, "ph": 6.5},
  "Mango": {"N": 60.2, "P": 49.9, "K": 52.2, "ph": 6.5},
  "Nutmeg": {"N": 59.3, "P": 49.8, "K": 52.0, "ph": 6.5},
  "Okra": {"N": 60.8, "P": 48.6, "K": 51.2, "ph": 6.5},
  "Papaya": {"N": 59.0, "P": 51.4, "K": 48.6, "ph": 6.5},
  "Pineapple": {"N": 58.1, "P": 51.4, "K": 48.5, "ph": 6.5},
  "Rice": {"N": 85.4, "P": 49.7, "K": 39.7, "ph": 6.2},
  "Rubber": {"N": 61.5, "P": 52.5, "K": 48.8, "ph": 5.5},
  "Sapota": {"N": 57.4, "P": 48.8, "K": 49.5, "ph": 6.4},
  "Snake gourd": {"N": 58.1, "P": 49.5, "K": 48.9, "ph": 6.5},
  "Tapioca": {"N": 57.4, "P": 50.2, "K": 51.8, "ph": 6.4},
  "Tea": {"N": 58.8, "P": 50.2, "K": 49.4, "ph": 5.5},
  "Tomato": {"N": 60.3, "P": 51.6, "K": 48.2, "ph": 6.4},
  "Turmeric": {"N": 75.8, "P": 50.2, "K": 100.3, "ph": 6.0},
  "Vanilla": {"N": 60.8, "P": 49.1, "K": 47.6, "ph": 6.5}
}

def predict_top_crops(n, p, k, temp, humidity, ph, rainfall, top_n=4):
    if not crop_model:
        return []
    
    # 1. Primary AI Prediction (Climate + Soil)
    input_data = pd.DataFrame(
        [[n, p, k, temp, humidity, ph, rainfall]],
        columns=['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']
    )
    probs = crop_model.predict_proba(input_data)[0]
    classes = crop_model.classes_
    
    # Get initial top N candidates from ML
    ml_candidates = [classes[idx] for idx in probs.argsort()[-top_n:][::-1]]
    
    # 2. Heuristic Soil Profile Override (Signature Matching)
    # This helps when weather fallback data contradicts the user's specific soil inputs.
    soil_matches = []
    for crop, profile in SOIL_PROFILES.items():
        # Simple Euclidean-ish distance for soil features
        score = (
            abs(n  - profile['N']) / 20 + 
            abs(p  - profile['P']) / 20 + 
            abs(k  - profile['K']) / 20 + 
            abs(ph - profile['ph']) * 2
        )
        if score < 1.0: # Tight match threshold
            soil_matches.append((crop, score))
    
    # Sort matches by score
    soil_matches.sort(key=lambda x: x[1])
    
    # Merge: Prioritize Soil matches if extremely strong, then ML predictions
    final_crops = []
    # Add top 2 soil matches if not already in ML top
    for crop, score in soil_matches[:2]:
        if crop not in final_crops:
            final_crops.append(crop)
            
    # Add ML candidates
    for crop in ml_candidates:
        if crop not in final_crops:
            final_crops.append(crop)
            
    return final_crops[:top_n]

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
