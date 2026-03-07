import re

file_path = r'c:\Users\aksha\.gemini\antigravity\scratch\Minor-project\templates\core\result.html'
with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Look for the section subtitle line
pattern = r'Ranking Suitability.*Intelligence Forecast.*'
# Actually let's just grep for the curly braces
matches = re.findall(r'\{\{.*?\}\}', content)
print("Found template tags:")
for m in matches:
    print(f"Tag: '{m}'")

# Check the specific line
target_line_pattern = r'Forecast — <span style="color: #ffffff;">(.*?)\s*</span>'
match = re.search(target_line_pattern, content)
if match:
    print(f"Content inside span: '{match.group(1)}'")
else:
    print("Pattern not found in file.")
