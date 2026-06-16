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

venues = len(data)
papers = sum(len(v['papers']) for v in data)
a = sum(1 for v in data if v.get('ccfRank') == 'A')
b = sum(1 for v in data if v.get('ccfRank') == 'B')
c = sum(1 for v in data if v.get('ccfRank') == 'C')

print(f'Venues: {venues}')
print(f'Papers: {papers}')
print(f'A: {a}, B: {b}, C: {c}')

years = {}
for v in data:
    for p in v['papers']:
        y = str(p.get('year', 'unknown'))
        years[y] = years.get(y, 0) + 1
print(f'Year distribution: {years}')

top = sorted(data, key=lambda v: len(v['papers']), reverse=True)[:10]
print('\nTop 10 venues:')
for v in top:
    print(f"  {v['venue']} ({v['ccfRank']}) - {len(v['papers'])} papers")
