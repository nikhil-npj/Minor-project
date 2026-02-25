import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
import joblib
import os

# Ensure model directory exists
os.makedirs('ml_models', exist_ok=True)

# Load dataset
df = pd.read_csv('ml_training/datasets/crop_recommendation.csv')

# Features and Target
X = df[['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']]
y = df['label']

# Split data
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Train model
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# Save model
joblib.dump(model, 'ml_models/crop_model.pkl')
print(f"Crop model trained with accuracy: {model.score(X_test, y_test):.2f}")
