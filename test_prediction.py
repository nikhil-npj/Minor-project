import joblib
import pandas as pd
import os

model_path = r'c:\Users\aksha\.gemini\antigravity\scratch\Minor-project\ml_models\crop_model.pkl'
model = joblib.load(model_path)

# Chilli values from dataset (line 34)
n, p, k = 21, 71, 55
ph = 5.5
# Malappuram fallback weather
temp = 28
humidity = 76
rainfall = 241 

input_data = pd.DataFrame(
    [[n, p, k, temp, humidity, ph, rainfall]],
    columns=['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']
)

probs = model.predict_proba(input_data)[0]
classes = model.classes_
top_indices = probs.argsort()[::-1]

print("Top 10 predictions for Chilli NPK in Malappuram Weather (Rain=241):")
for i in range(10):
    idx = top_indices[i]
    print(f"{i+1}. {classes[idx]}: {probs[idx]:.4f}")
