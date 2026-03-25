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

DISTRICT_COORDS = {
    'Thiruvananthapuram': (8.5241, 76.9366), 'Kochi': (9.9312, 76.2673),
    'Kozhikode': (11.2588, 75.7804), 'Wayanad': (11.6854, 76.1320),
    'Idukki': (9.8503, 76.9711), 'Palakkad': (10.7867, 76.6547),
    'Kottayam': (9.5916, 76.5222), 'Alappuzha': (9.4981, 76.3388),
    'Kollam': (8.8932, 76.6141), 'Pathanamthitta': (9.2648, 76.7870),
    'Thrissur': (10.5276, 76.2144), 'Malappuram': (11.0735, 76.0740),
    'Kannur': (11.8745, 75.3704), 'Kasaragod': (12.5101, 74.9852),
}

def get_weather_icon(date_obj, district_name='Kerala'):
    import hashlib
    # Deterministic pseudo-random weather for visual impact
    seed = f"{date_obj.isoformat()}-{district_name}"
    h = int(hashlib.md5(seed.encode()).hexdigest(), 16) % 100
    
    # Simple seasonal logic for Kerala
    is_monsoon = date_obj.month in [6, 7, 8, 9, 10, 11]
    rain_chance = 35 if is_monsoon else 12
    
    if h < rain_chance:
        if h < (rain_chance * 0.2): return '⛈️' # Storm
        if h < (rain_chance * 0.5): return '🌧️' # Heavy Rain
        return '🌦️' # Mild Rain
    if h < 25:
        return '☁️' # Cloudy
    return None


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
    
    crop = crop_name.lower().strip()
    
    # Specific timelines for common crops
    timelines = {
        'rice': [
            {'day': 0, 'title': 'Sowing / Nursery', 'desc': 'Sow seeds in nursery.'},
            {'day': 25, 'title': 'Transplanting', 'desc': 'Transplant seedlings to main field.'},
            {'day': 40, 'title': 'First Top Dressing', 'desc': 'Apply nitrogen fertilizer and weed the field.'},
            {'day': 65, 'title': 'Booting Stage', 'desc': 'Crucial stage for soil moisture. Monitor for pests.'},
            {'day': 90, 'title': 'Flowering Stage', 'desc': 'Ensure adequate water and pest control.'},
            {'day': 130, 'title': 'Harvest Ready', 'desc': 'Grain becomes hard and turns yellow. Drain water before harvest.'}
        ],
        'maize': [
            {'day': 0, 'title': 'Sowing Day', 'desc': 'Sow seeds at regular spacing.'},
            {'day': 20, 'title': 'First Weeding / Thinning', 'desc': 'Remove unwanted seedlings and weeds.'},
            {'day': 35, 'title': 'Top Dressing', 'desc': 'Apply first dose of nitrogen fertilizer.'},
            {'day': 60, 'title': 'Tasseling / Silking', 'desc': 'Critical water stage. Monitor for fall armyworm.'},
            {'day': 85, 'title': 'Grain Filling', 'desc': 'Maintain soil moisture. Second fertilizer dressing if needed.'},
            {'day': 110, 'title': 'Harvest Ready', 'desc': 'Cobs dry out and outer cover turns pale.'}
        ],
        'tomato': [
            {'day': 0, 'title': 'Nursery / Sowing', 'desc': 'Sow seeds in trays or nursery.'},
            {'day': 25, 'title': 'Transplanting', 'desc': 'Move to main field. Stake the plants if needed.'},
            {'day': 45, 'title': 'First Pruning / Staking', 'desc': 'Remove lower leaves, ensure support.'},
            {'day': 60, 'title': 'Initial Flowering', 'desc': 'Apply potassium-rich fertilizer. Watch for blight.'},
            {'day': 80, 'title': 'Fruiting Stage', 'desc': 'Maintain consistent watering to prevent fruit cracking.'},
            {'day': 100, 'title': 'Harvest Ready', 'desc': 'Start picking ripe fruits carefully.'}
        ],
        'banana': [
            {'day': 0, 'title': 'Planting Suckers', 'desc': 'Plant healthy suckers in well-prepared pits.'},
            {'day': 60, 'title': 'First Fertilizer', 'desc': 'Apply balanced fertilizer.'},
            {'day': 120, 'title': 'Desuckering', 'desc': 'Remove unwanted side suckers to promote main plant growth.'},
            {'day': 180, 'title': 'Propping', 'desc': 'Provide support to prevent falling from wind.'},
            {'day': 240, 'title': 'Flowering', 'desc': 'Flower bud emerges. Monitor for pests.'},
            {'day': 330, 'title': 'Harvest Ready', 'desc': 'Bunches mature and corners become rounded.'}
        ]
    }
    
    vegetables = ['cucumber', 'chilli', 'brinjal', 'okra', 'ash gourd', 'snake gourd', 'bitter gourd', 'tapioca', 'tomato']
    pulses = ['black gram', 'green gram', 'cowpea', 'lentil', 'pigeon pea']
    spices = ['turmeric', 'ginger', 'black pepper', 'clove', 'cardamom', 'cinnamon', 'nutmeg', 'pepper']
    perennials = ['coffee', 'coconut', 'tea', 'rubber', 'mango', 'jackfruit', 'guava', 'papaya', 'custard apple', 'sapota', 'pineapple', 'arecanut', 'cocoa', 'vanilla', 'apple']
    
    # Ensure harvest day matches the global configuration
    harvest_day = CROP_GROWING_DAYS.get(crop_name.capitalize(), 120)
    
    if crop in timelines:
        events = timelines[crop]
        # Update last event to match CROP_GROWING_DAYS
        if events:
            events[-1]['day'] = harvest_day
    elif crop in vegetables:
        events = [
            {'day': 0, 'title': 'Nursery / Sowing', 'desc': f'Begin {crop_name} cultivation. Ensure optimal soil moisture for germination.'},
            {'day': int(harvest_day * 0.15), 'title': 'Early Establishment', 'desc': 'First leaves appearing. Monitor for early pests like aphids.'},
            {'day': int(harvest_day * 0.35), 'title': 'Vegetative Focus', 'desc': 'Apply balanced fertilizer. Support the plants if they are climbing or tall.'},
            {'day': int(harvest_day * 0.55), 'title': 'Flowering Phase', 'desc': 'Critical period for water. Avoid overhead irrigation if possible.'},
            {'day': int(harvest_day * 0.75), 'title': 'Fruit/Tuber Development', 'desc': f'The {crop_name} is now setting yield. Maintain consistent nutrition.'},
            {'day': harvest_day, 'title': 'Harvest Ready', 'desc': f'Check {crop_name} maturity criteria. Begin picking for peak quality.'}
        ]
    elif crop in pulses:
        events = [
            {'day': 0, 'title': f'Sowing {crop_name.title()}', 'desc': 'Sow seeds at specific spacing. Ensure no waterlogging.'},
            {'day': int(harvest_day * 0.15), 'title': 'Weed Competition Control', 'desc': 'Remove weeds early to ensure pulse crop establishment.'},
            {'day': int(harvest_day * 0.35), 'title': 'Active Growth', 'desc': 'Roots are establishing nodules. Monitor for leaf-eating pests.'},
            {'day': int(harvest_day * 0.55), 'title': 'First Flowers', 'desc': 'Maintain light moisture. Do not let soil dry out during flowering.'},
            {'day': int(harvest_day * 0.75), 'title': 'Pod Filling', 'desc': 'Pods are maturing. Ensure minimal stress on the plants.'},
            {'day': harvest_day, 'title': 'Harvest Time', 'desc': 'Pods should be dry and brittle. Optimal time for collection.'}
        ]
    elif crop in spices:
        events = [
            {'day': 0, 'title': 'Rhizome/Cutting Planting', 'desc': f'Plant {crop_name} in shade/sun as required. Add initial organic base.'},
            {'day': int(harvest_day * 0.2), 'title': 'Sprouting Check', 'desc': 'Confirm even sprouting. Mulch well to retain moisture.'},
            {'day': int(harvest_day * 0.4), 'title': 'Root/Vine Establishment', 'desc': 'Apply second dose of compost. Support any climbing vines.'},
            {'day': int(harvest_day * 0.6), 'title': 'Major Sucker/Stem Growth', 'desc': f'Main vegetative period for {crop_name}. Keep area weed-free.'},
            {'day': int(harvest_day * 0.8), 'title': 'Maturation Start', 'desc': 'Avoid excess Nitrogen now. Slow down irrigation slightly.'},
            {'day': harvest_day, 'title': 'Harvest Ready', 'desc': 'Ready to extract. Plan for drying/processing immediately.'}
        ]
    elif crop in perennials:
        events = [
            {'day': 0, 'title': f'Sapling Planting ({crop_name.title()})', 'desc': 'Dig large pits. Mix topsoil with compost and plant carefully.'},
            {'day': int(harvest_day * 0.2), 'title': 'Survival Monitoring', 'desc': 'Crucial establishment phase. Ensure no sapling mortality due to dryness.'},
            {'day': int(harvest_day * 0.4), 'title': 'First Manuring', 'desc': 'Apply organic fertilizer around the base drip line.'},
            {'day': int(harvest_day * 0.6), 'title': 'Growth Training', 'desc': f'Pruning and training if needed. Check for trunk/stem borers.'},
            {'day': int(harvest_day * 0.8), 'title': 'Pre-Yield Phase', 'desc': 'Transitioning to active yield. Adjust watering frequency.'},
            {'day': harvest_day, 'title': 'First Harvest Cycle', 'desc': f'Initial harvest or maturity reached for {crop_name}.'}
        ]
    else:
        # High-impact Generic fallback
        events = [
            {'day': 0, 'title': f'Planting {crop_name.title()}', 'desc': f'Start of your {crop_name} journey. Focus on soil contact.'},
            {'day': int(harvest_day * 0.2), 'title': 'Seedling Emergence', 'desc': 'Monitor for uniform growth. Water gently to avoid dislodging.'},
            {'day': int(harvest_day * 0.4), 'title': 'Primary Nutrition', 'desc': f'Critical for {crop_name} to receive its first big nutrient boost.'},
            {'day': int(harvest_day * 0.6), 'title': 'Peak Vegetative State', 'desc': 'Plant architecture is forming. Check for leaf disease signs.'},
            {'day': int(harvest_day * 0.8), 'title': 'Final Maturation', 'desc': 'Reduce water slightly to encourage ripening/firming.'},
            {'day': harvest_day, 'title': 'Full Maturity', 'desc': f'Congratulations! Your {crop_name} is ready for harvesting.'}
        ]
    
    # Safety sort to ensure timeline is always chronological
    events = sorted(events, key=lambda x: x['day'])
    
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


def get_crop_status(crop_name, days_elapsed, crop_id):
    # Fixed seed for consistent behavior for a single crop instance
    seed = (crop_id * 13) % 100
    crop = crop_name.lower().strip()
    
    vegetables = ['cucumber', 'chilli', 'brinjal', 'okra', 'ash gourd', 'snake gourd', 'bitter gourd', 'tapioca', 'tomato']
    pulses = ['black gram', 'green gram', 'cowpea', 'lentil', 'pigeon pea']
    spices = ['turmeric', 'ginger', 'black pepper', 'clove', 'cardamom', 'cinnamon', 'nutmeg', 'pepper']
    perennials = ['coffee', 'coconut', 'tea', 'rubber', 'mango', 'jackfruit', 'guava', 'papaya', 'custard apple', 'sapota', 'pineapple', 'arecanut', 'cocoa', 'vanilla', 'apple']
    
    status_title = "Optimal Growth"
    status_desc = f"Based on current data for your {crop_name}, soil moisture is within target range for this phase."
    actions = []
    
    if days_elapsed < 7:
        status_title = "Establishment Phase"
        if crop in perennials:
            status_title = "Sapling Adaptation"
            status_desc = f"Your {crop_name} sapling is currently adjusting its roots to the new soil environment. Focus on stability."
            actions = [
                {"title": "Check Support", "desc": "Ensure the sapling is firmly staked to prevent wind damage.", "type": "info"},
                {"title": "Drip Check", "desc": "Maintain constant, slow moisture near the root ball.", "type": "success"}
            ]
        elif crop in spices:
            status_title = "Rhizome Sprouting"
            status_desc = f"The buried {crop_name} nodes are starting to break dormancy. Do not disturb the topsoil."
            actions = [
                {"title": "Shade Check", "desc": f"Ensure {crop_name} has 50% shade to prevent rhizome drying.", "type": "warning"},
                {"title": "Moisture depth", "desc": "Check moisture 3 inches deep; only surface-water if dry.", "type": "info"}
            ]
        elif crop in pulses:
            status_title = "Germination Phase"
            status_desc = f"Your {crop_name} seeds are emerging. They are highly sensitive to soil crusting."
            actions = [
                {"title": "Crust Breaking", "desc": "Gently break any hardened topsoil to help sprouts emerge.", "type": "warning"},
                {"title": "Bird Deterrent", "desc": "Seeds are attractive to birds now. Inspect the field hourly.", "type": "info"}
            ]
        else: # Vegetables / Default
            status_desc = f"Your {crop_name} is currently rooting. Maintain surface moisture for uniform emergence."
            actions = [
                {"title": "Check Soil Moisture", "desc": "Surface should be damp but not soggy to prevent damping off.", "type": "info"},
                {"title": "Snail Guard", "desc": "Watch for snails and slugs that eat tender new sprouts.", "type": "warning"}
            ]
    elif seed < 15:
        status_title = "Nearing Phase Shift"
        status_desc = f"Your {crop_name} is approaching its next major growth milestone. Support indices are healthy."
        actions = [
            {"title": "Secondary Manuring", "desc": f"Prepare organic fertilizer for the week ahead.", "type": "warning"},
            {"title": "Clean Drainage", "desc": "Ensure field channels are clear before possible rain.", "type": "info"}
        ]
    elif seed < 35:
        status_title = "Minor Resource Stress"
        status_desc = f"Historical data suggests Day {days_elapsed} might see slight nutrient depletion for {crop_name}."
        actions = [
            {"title": "Nitrogen Boost", "desc": f"Apply a light dose of booster to ensure canopy closure.", "type": "warning"},
            {"title": "Pest Shield", "desc": "Apply Neem oil spray to prevent early borer attacks.", "type": "info"}
        ]
    else:
        status_title = "Healthy Progression"
        status_desc = f"General growth parameters for {crop_name} are stable. No local alerts found."
        actions = [
            {"title": "Routine Inspection", "desc": "Check underside of leaves for early egg-laying by pests.", "type": "info"},
            {"title": "Balanced Watering", "desc": "Maintain the current irrigation schedule for stability.", "type": "success"}
        ]
        
    return status_title, status_desc, actions
