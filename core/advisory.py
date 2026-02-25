import random
from datetime import date, timedelta

# Typical growing days to harvest for each supported crop
CROP_GROWING_DAYS = {
    'Rice': 120, 'Maize': 90, 'Black gram': 70, 'Green gram': 75, 'Cowpea': 90,
    'Coconut': 365, 'Rubber': 365, 'Coffee': 365, 'Tea': 365, 'Cocoa': 365,
    'Arecanut': 365, 'Black Pepper': 365, 'Cardamom': 365, 'Ginger': 240,
    'Turmeric': 270, 'Clove': 365, 'Nutmeg': 365, 'Cinnamon': 365, 'Vanilla': 365,
    'Banana': 300, 'Mango': 120, 'Papaya': 270, 'Pineapple': 450, 'Jackfruit': 365,
    'Guava': 180, 'Sapota': 180, 'Custard Apple': 180, 'Tapioca': 300,
    'Bitter gourd': 90, 'Snake gourd': 90, 'Ash gourd': 120, 'Brinjal': 120,
    'Okra': 90, 'Tomato': 100, 'Chilli': 150, 'Cucumber': 60
}


def _rain_label(mm):
    if mm < 2:   return "dry conditions"
    if mm < 8:   return "light showers"
    if mm < 20:  return "moderate rainfall"
    return "heavy rainfall"


def _temp_label(t):
    if t < 22: return "cool temperatures"
    if t < 28: return "warm temperatures"
    if t < 33: return "hot conditions"
    return "very high heat"


def generate_crop_rationale(crop, n, p, k, ph, current_weather, harvest_weather=None):
    """
    Builds a 2–3 sentence human-readable explanation for recommending this crop,
    using soil inputs, current weather, and predicted harvest-time weather.
    """
    days = CROP_GROWING_DAYS.get(crop, 120)
    harvest_date = date.today() + timedelta(days=days)
    rationale_parts = []

    # Soil suitability sentence
    soil_note = ""
    if n > 80:
        soil_note = f"high nitrogen content ({n} kg/ha)"
    elif n < 30:
        soil_note = f"low nitrogen soil ({n} kg/ha)"
    else:
        soil_note = f"balanced nitrogen level ({n} kg/ha)"

    ph_note = ""
    if 5.5 <= ph <= 7.0:
        ph_note = f"ideal pH ({ph})"
    elif ph < 5.5:
        ph_note = f"acidic soil (pH {ph})"
    else:
        ph_note = f"alkaline soil (pH {ph})"

    rationale_parts.append(
        f"Your soil has {soil_note} and {ph_note}, which suits {crop} cultivation."
    )

    # Current climate sentence
    if current_weather:
        ct = current_weather.get('temp', 27)
        cr = current_weather.get('rainfall', 150)
        rationale_parts.append(
            f"Current climate in your region shows {_temp_label(ct)} ({ct}°C) "
            f"and {_rain_label(cr)}, favourable for the planting stage of {crop}."
        )

    # Harvest forecast sentence
    if harvest_weather:
        ht = harvest_weather.get('temp', 27)
        hr = harvest_weather.get('rainfall', 150)
        src = harvest_weather.get('source', 'historical data')
        rationale_parts.append(
            f"At expected harvest (~{harvest_date.strftime('%b %Y')}, ~{days} days), "
            f"forecasted conditions (based on {src}) indicate {_temp_label(ht)} ({ht}°C) "
            f"with {_rain_label(hr)} — suitable for {crop} maturation and harvest."
        )
    else:
        rationale_parts.append(
            f"Estimated harvest around {harvest_date.strftime('%b %Y')} (~{days} days from now)."
        )

    return ' '.join(rationale_parts)


def get_growth_stage(planting_date):
    days = (date.today() - planting_date).days
    if days < 0: return "Not Started", days
    
    # Generic stages (can be customized per crop)
    if days <= 15: return "Germination", days
    elif days <= 45: return "Vegetative", days
    elif days <= 90: return "Flowering/Fruiting", days
    else: return "Harvesting", days

def get_crop_advice(crop_name, days):
    # Simplified Dictionary-based advice
    crop_name = crop_name.lower()
    
    advice_db = {
        'rice': {
            'germination': "Keep soil moist but not flooded.",
            'vegetative': "Maintain water level at 2-3 cm. Apply Urea if needed.",
            'flowering': "Critical water stage. Prevent draining.",
            'harvesting': "Drain water 10 days before harvest."
        },
        'banana': {
            'germination': "Ensure sucker has good root system.",
            'vegetative': "Apply Potassium rich fertilizer. Remove weeds.",
            'flowering': "Propping may be required for support.",
            'harvesting': "Harvest when fingers satisfy angularity."
        },
        'default': {
            'germination': "Ensure proper watering.",
            'vegetative': "Monitor for pests and weeds.",
            'flowering': "Ensure adequate irrigation.",
            'harvesting': "Check maturity signs before harvest."
        }
    }
    
    target_crop = crop_name if crop_name in advice_db else 'default'
    
    if days <= 15: stage = 'germination'
    elif days <= 45: stage = 'vegetative'
    elif days <= 90: stage = 'flowering'
    else: stage = 'harvesting'
    
    return advice_db[target_crop][stage]

def get_weather_alert(district):
    # Mock simulation
    alerts = [
        "Heavy rainfall expected next 2 days. Secure harvested crops.",
        "High humidity predicted. Watch out for fungal diseases.",
        "Dry spell approaching. Ensure irrigation system is ready.",
        "Clear skies. Good time for fertilizer application.",
        "Moderate winds. Assessment recommended for tall crops."
    ]
    # Deterministic pseudo-random based on district name length for consistency during session
    idx = len(district) % len(alerts)
    return alerts[idx]

def get_crop_timeline(crop_name, planting_date):
    """
    Generates a timeline of events based on planting date and crop type.
    """
    from datetime import timedelta
    
    # Base timeline events (offsets in days)
    # This can be customized per crop in a real app
    events = [
        {'day': 0, 'title': 'Planting Day', 'desc': 'Seed/Sapling planted.'},
        {'day': 15, 'title': 'Germination / Rooting', 'desc': 'Ensure soil moisture is maintained. First weeding if necessary.'},
        {'day': 30, 'title': 'First Fertilizer', 'desc': 'Apply Nitrogen-rich fertilizer for vegetative growth.'},
        {'day': 45, 'title': 'Vegetative Phase', 'desc': 'Monitor for early pests. Ensure good drainage.'},
        {'day': 60, 'title': 'Second Fertilizer', 'desc': 'Apply balanced NPK. Check for deficiency signs.'},
        {'day': 90, 'title': 'Flowering / Fruiting', 'desc': 'Crucial water stage. Do not let soil dry out completely.'},
        {'day': 120, 'title': 'Harvest Ready', 'desc': 'Check maturity indices. Plan for harvesting.'}
    ]
    
    timeline = []
    today = date.today()
    
    for event in events:
        event_date = planting_date + timedelta(days=event['day'])
        status = 'Done' if event_date < today else ('Today' if event_date == today else 'Upcoming')
        
        timeline.append({
            'date': event_date,
            'days_offset': event['day'],
            'title': event['title'],
            'description': event['desc'],
            'status': status
        })
        
    return timeline
