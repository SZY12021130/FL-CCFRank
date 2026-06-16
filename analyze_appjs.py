import json

with open('app.js', 'r', encoding='utf-8') as f:
    content = f.read()

# Find the end of FL_DATA array
# The data starts with 'const FL_DATA = [' and ends with '];\n'
start_marker = 'const FL_DATA = ['
start = content.find(start_marker)
if start < 0:
    print("Start marker not found")
    exit(1)

# We need to find the matching '];' that ends the array
# Since the JSON is huge and possibly minified, we can try parsing from start
json_start = start + len(start_marker) - 1  # include '['

# Try increasing end positions
best_end = -1
for i in range(json_start + 1000, len(content)):
    if content[i] == ']' and content[i+1] == ';':
        try:
            json.loads(content[json_start:i+1])
            best_end = i + 2  # after '];'
            break
        except json.JSONDecodeError:
            continue

if best_end < 0:
    print("Could not find JSON end")
    exit(1)

print(f"JSON data length: {best_end - json_start} chars")
print(f"Logic starts at: {best_end}")
print(f"Logic preview (first 200 chars):")
print(content[best_end:best_end+200])
print(f"\nTotal file size: {len(content)} chars")
