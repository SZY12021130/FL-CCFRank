import json, re

with open('app.js', 'r', encoding='utf-8') as f:
    content = f.read()
start = content.find('const FL_DATA = [' )
end = content.find('];\n\n// ===== App Logic =====')
data_code = content[start:end+1]
prefix = 'const FL_DATA = '
if data_code.startswith(prefix):
    data_code = data_code[len(prefix):]
fl_data = json.loads(data_code)
print(f'Existing FL_DATA venues: {len(fl_data)}')
total = sum(len(v['papers']) for v in fl_data)
print(f'Total papers in FL_DATA: {total}')
for v in fl_data:
    print(f'  {v["venue"]} ({v["ccfRank"]}): {len(v["papers"])} papers')

with open('dblp_papers.json', 'r', encoding='utf-8') as f:
    dblp = json.load(f)
print(f'\nDBLP venues: {len(dblp)}')
for k,v in dblp.items():
    if v:
        print(f'  {k}: {len(v)} papers')
    else:
        print(f'  {k}: {len(v)} papers (EMPTY)')
