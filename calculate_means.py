import pandas as pd
import json

df = pd.read_csv(r'c:\Users\aksha\.gemini\antigravity\scratch\Minor-project\ml_training\datasets\crop_recommendation.csv')
means = df.groupby('label')[['N', 'P', 'K', 'ph']].mean().to_dict('index')

print(json.dumps(means, indent=2))
