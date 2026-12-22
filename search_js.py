# -*- coding: utf-8 -*-
import re

with open("app-DOZB23Me.js", encoding="utf-8") as f:
    js = f.read()

# Find context around 'Ferheng' and 'Dictionary' and 'ferheng'
for kw in ["Ferheng", "Dictionary", "ferheng", "pageData", "maxResults", "totalCount"]:
    print(f"\n========= occurrences of {kw} =========")
    for m in re.finditer(re.escape(kw), js):
        start = max(0, m.start()-120)
        end = min(len(js), m.end()+200)
        snippet = js[start:end]
        print(f"...{snippet}...")
        print("-"*60)
        # only show first 5 per keyword
        break  # remove to see all

# Look for axios/fetch/get/post patterns with nearby url strings
print("\n========= axios-like patterns =========")
patterns = [
    r'\.get\(["\']([^"\']+)["\']',
    r'\.post\(["\']([^"\']+)["\']',
    r'axios\(["\']([^"\']+)["\']',
    r'fetch\(["\']([^"\']+)["\']',
    r'url:\s*["\']([^"\']+)["\']',
    r'["\']/index\.php/[^"\']*["\']',
    r'["\']/api/[^"\']*["\']',
]
for p in patterns:
    found = set(re.findall(p, js))
    if found:
        print(f"pattern {p[:40]}:")
        for x in sorted(found):
            print("   ", x)
