#!/usr/bin/env python3
"""Update app.js with merged data."""
import json
import re

PROJECT = r"C:/Users/user/Desktop/FL-CCF-Explorer"
MERGED = json.load(open(f"{PROJECT}/fl_data_merged.json", 'r', encoding='utf-8'))
DATA_JSON = json.dumps(MERGED, ensure_ascii=False)

with open(f"{PROJECT}/app.js", 'r', encoding='utf-8') as f:
    app_js = f.read()

start = app_js.find("const FL_DATA = [")
end = app_js.find("// ===== App Logic =====")

if start >= 0 and end >= 0:
    new_js = f"const FL_DATA = {DATA_JSON};\n\n{app_js[end:]}"
    with open(f"{PROJECT}/app.js", 'w', encoding='utf-8') as f:
        f.write(new_js)
    print(f"Updated app.js with {len(MERGED)} venues, {sum(len(v['papers']) for v in MERGED)} papers")
else:
    print(f"ERROR: markers not found (start={start}, end={end})")
