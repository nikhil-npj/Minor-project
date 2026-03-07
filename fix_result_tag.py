import os

path = r'c:\Users\aksha\.gemini\antigravity\scratch\Minor-project\templates\core\result.html'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# Replace the specific split tag
content = content.replace('— <span style="color: #ffffff;">{{\n                location }}</span>', '— <span style="color: #ffffff;">{{ location }}</span>')

with open(path, 'w', encoding='utf-8') as f:
    f.write(content)
