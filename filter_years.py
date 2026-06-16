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

# Filter papers to only 2024-2026
for v in data:
    v['papers'] = [p for p in v['papers'] if str(p.get('year')) in ('2024', '2025', '2026')]

# Remove venues with 0 papers after filtering
data = [v for v in data if len(v['papers']) > 0]

new_json = json.dumps(data, ensure_ascii=False, separators=(',', ':'))

new_content = content[:start] + 'const FL_DATA = ' + new_json + ';' + content[best_end:]

with open('app.js', 'w', encoding='utf-8') as f:
    f.write(new_content)

print(f'Filtered to {len(data)} venues')
total = sum(len(v['papers']) for v in data)
print(f'Total papers 2024-2026: {total}')
