import json

with open('app.js', 'r', encoding='utf-8') as f:
    content = f.read()

marker = 'const FL_DATA = ['
start = content.find(marker)
json_start = start + len(marker) - 1

best_end = -1
for i in range(json_start + 1000, len(content)):
    if content[i] == ']' and content[i+1] == ';':
        try:
            json.loads(content[json_start:i+1])
            best_end = i + 2
            break
        except json.JSONDecodeError:
            continue

data = json.loads(content[json_start:best_end-1])

for v in data:
    print(f"{v['venue']} | {v['type']} | {v['ccfRank']} | {len(v['papers'])} papers")
