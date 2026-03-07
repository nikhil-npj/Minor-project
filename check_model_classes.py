import joblib
import os
import sys

# Add the project directory to sys.path to find core.ml_utils if needed, 
# although we just need the model path here.

model_path = r'c:\Users\aksha\.gemini\antigravity\scratch\Minor-project\ml_models\crop_model.pkl'
if os.path.exists(model_path):
    model = joblib.load(model_path)
    print("Classes in model:", list(model.classes_))
else:
    print("Model not found at", model_path)
