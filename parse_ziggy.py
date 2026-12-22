# -*- coding: utf-8 -*-
import requests, json, re, html
from bs4 import BeautifulSoup

URL = "https://tirsik.net/index.php/ferheng"
headers = {"User-Agent": "Mozilla/5.0"}
resp = requests.get(URL, headers=headers, timeout=30)
resp.encoding = "utf-8"
text = resp.text

# The Ziggy object is defined as const Ziggy = {...}; but it's large and spans multiple lines.
# Let's find it more robustly: find 'const Ziggy' then balance braces.
idx = text.find("const Ziggy")
print("const Ziggy found at:", idx)
start = text.find("{", idx)
print("open brace at:", start)

# Walk and balance braces, respecting strings
depth = 0
i = start
in_str = False
str_ch = None
escape = False
end = None
while i < len(text):
    c = text[i]
    if escape:
        escape = False
    elif c == "\\":
        escape = True
    elif in_str:
        if c == str_ch:
            in_str = False
    else:
        if c in ('"', "'", "`"):
            in_str = True
            str_ch = c
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                end = i + 1
                break
    i += 1

print("end brace at:", end)
ziggy_str = text[start:end]
try:
    ziggy = json.loads(ziggy_str)
    with open("ziggy_full.json", "w", encoding="utf-8") as f:
        json.dump(ziggy, f, ensure_ascii=False, indent=2)
    print("Parsed Ziggy OK. base:", ziggy.get("url"))
    routes = ziggy.get("routes", {})
    # Print dictionary/search/word related routes
    print("\n=== dictionary/word/search/ferheng routes ===")
    for name, info in routes.items():
        uri = info.get("uri", "")
        methods = info.get("methods", [])
        if any(kw in name.lower() or kw in uri.lower() for kw in ["dict","ferheng","word","search","peyv","term","meaning","alphabet","letter","data."]):
            print(f"{name}: /{uri} [{','.join(methods)}]")
    print("\n=== ALL routes (just name -> uri) ===")
    for name, info in routes.items():
        print(f"{name}: /{info.get('uri','')} [{','.join(info.get('methods',[]))}]")
except Exception as e:
    print("Parse failed:", e)
    with open("ziggy_raw_extracted.txt", "w", encoding="utf-8") as f:
        f.write(ziggy_str)
    print("Saved raw to ziggy_raw_extracted.txt, len:", len(ziggy_str))
