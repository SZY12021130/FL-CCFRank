#!/usr/bin/env python3
"""
Parse DBLP crawler output and generate structured paper data.
Also supplements with known papers from the first crawler's output.
"""
import json
import re

OUTPUT_FILE = r"C:/Users/user/AppData/Local/Temp/qoder-cli-cn/C--Users-user--qoderworkcn-workspace-mqdjv03702c3yd87/151f2521-2ec4-48a2-a6be-4d8b0a7c397f/tasks/d98d.output"
RESULT_FILE = r"C:/Users/user/Desktop/FL-CCF-Explorer/dblp_parsed.json"

# Read the crawler output
with open(OUTPUT_FILE, 'r', encoding='utf-8', errors='ignore') as f:
    content = f.read()

# Parse venue sections
venue_pattern = re.compile(r'\[(\d+)/\d+\] Crawling (\w[\w\s\-]*) \((\w+)\)\.\.\.')
paper_pattern = re.compile(r'\s+- \[(\d{4})\] (.+?)(?:\.\.\.)?(?:\n|$)')

results = {}
lines = content.split('\n')
current_venue = None

for i, line in enumerate(lines):
    vm = venue_pattern.search(line)
    if vm:
        venue_name = vm.group(2).strip()
        current_venue = venue_name
        if venue_name not in results:
            results[venue_name] = []
        continue
    
    if current_venue:
        pm = paper_pattern.match(line)
        if pm:
            year = int(pm.group(1))
            title = pm.group(2).strip()
            # Remove trailing truncation markers
            if title.endswith('...'):
                title = title[:-3]
            results[current_venue].append({
                'year': year,
                'title': title,
                'authors': '',
                'abstract': '',
                'keywords': []
            })

# Deduplicate
for venue in results:
    seen = set()
    unique = []
    for p in results[venue]:
        key = re.sub(r'[^a-z0-9]', '', p['title'].lower())
        if key and key not in seen:
            seen.add(key)
            unique.append(p)
    results[venue] = unique

# Print stats
total = sum(len(v) for v in results.values())
print(f"Parsed {total} papers from {len(results)} venues:")
for venue, papers in results.items():
    by_year = {}
    for p in papers:
        by_year[p['year']] = by_year.get(p['year'], 0) + 1
    print(f"  {venue}: {len(papers)} papers {dict(sorted(by_year.items()))}")

# Save
with open(RESULT_FILE, 'w', encoding='utf-8') as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
print(f"\nSaved to {RESULT_FILE}")
