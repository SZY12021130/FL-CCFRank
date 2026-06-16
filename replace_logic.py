import json

with open('app.js', 'r', encoding='utf-8') as f:
    content = f.read()

with open('new_logic.js', 'r', encoding='utf-8') as f:
    new_logic = f.read()

# Find JSON data end
start_marker = 'const FL_DATA = ['
start = content.find(start_marker)
json_start = start + len(start_marker) - 1

best_end = -1
for i in range(json_start + 1000, len(content)):
    if content[i] == ']' and content[i+1] == ';':
        try:
            json.loads(content[json_start:i+1])
            best_end = i + 2
            break
        except json.JSONDecodeError:
            continue

if best_end < 0:
    print("ERROR: could not find JSON end")
    exit(1)

data_part = content[:best_end]
new_app_js = data_part + new_logic

with open('app.js', 'w', encoding='utf-8') as f:
    f.write(new_app_js)

print(f"Updated app.js: {len(new_app_js)} chars")
