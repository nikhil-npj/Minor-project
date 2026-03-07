import os
import sys

# Add project root to path
PROJECT_ROOT = r'c:\Users\aksha\.gemini\antigravity\scratch\Minor-project'
sys.path.append(PROJECT_ROOT)

# Mock enough of Django to load ml_utils
import django
from django.conf import settings

if not settings.configured:
    settings.configure(
        BASE_DIR=PROJECT_ROOT,
        DEBUG=True,
    )
    django.setup()

from core.ml_utils import predict_top_crops

# Test Chilli values
n, p, k = 59, 52, 49
ph = 6.6
# Kerala high rain
temp, humidity, rainfall = 28, 76, 241

results = predict_top_crops(n, p, k, temp, humidity, ph, rainfall)
print("Top Recommendations with Signature Match:")
for i, crop in enumerate(results):
    print(f"{i+1}. {crop}")
