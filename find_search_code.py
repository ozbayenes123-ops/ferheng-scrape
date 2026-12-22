# -*- coding: utf-8 -*-
import re

with open("PageDictionary-C1GKsjJP.js", encoding="utf-8") as f:
    js = f.read()

# Find context around 'data.dictionary.search'
for m in re.finditer(r'data\.dictionary\.search', js):
    s = max(0, m.start()-500)
    e = min(len(js), m.end()+500)
    print("\n=== context ===")
    print(js[s:e])
    print("="*70)

# Find all 'route(' calls and their args
for m in re.finditer(r'route\("([^"]+)"', js):
    name = m.group(1)
    s = max(0, m.start()-150)
    e = min(len(js), m.end()+250)
    print(f"\n--- route('{name}') ---")
    print(js[s:e])

# Find fetch/axios usage
for kw in ["fetch(", "axios", "$http", ".get(", "XMLHttpRequest"]:
    for m in re.finditer(re.escape(kw), js):
        s = max(0, m.start()-150)
        e = min(len(js), m.end()+300)
        print(f"\n--- {kw} ---")
        print(js[s:e])
        break
