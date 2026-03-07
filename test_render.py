import os
import django
from django.conf import settings
from django.template import Template, Context, loader

PROJECT_ROOT = r'c:\Users\aksha\.gemini\antigravity\scratch\Minor-project'

if not settings.configured:
    settings.configure(
        DEBUG=True,
        BASE_DIR=PROJECT_ROOT,
        TEMPLATES=[{
            'BACKEND': 'django.template.backends.django.DjangoTemplates',
            'DIRS': [os.path.join(PROJECT_ROOT, 'templates')],
            'APP_DIRS': True,
        }],
        INSTALLED_APPS=['core'],
    )
    django.setup()

# Try to load the template
try:
    t = loader.get_template('core/result.html')
    # Mock some basic context
    context = {
        'location': 'TEST_LOCATION_MALAPPURAM',
        'results': [],
        'climate': {'temp': 20, 'rainfall': 100, 'ph': 6.0},
        'land_info': {'value': 1, 'unit': 'Acre'}
    }
    rendered = t.render(context)
    # Check if TEST_LOCATION_MALAPPURAM is in there
    if 'TEST_LOCATION_MALAPPURAM' in rendered:
        print("SUCCESS: Template renders location correctly.")
        # Print the relevant section
        idx = rendered.find('Ranked Suitability')
        print("Snippet:", rendered[idx:idx+150])
    else:
        print("FAILURE: Location not found in rendered output.")
        idx = rendered.find('Ranked Suitability')
        print("Snippet:", rendered[idx:idx+150])
except Exception as e:
    print(f"ERROR: {e}")
