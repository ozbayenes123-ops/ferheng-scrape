# -*- coding: utf-8 -*-
import requests, json

BASE = "https://tirsik.net/index.php"
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "ku,tr,en;q=0.9",
    "Referer": "https://tirsik.net/index.php/ferheng",
}

# Test the search endpoint with various params
tests = [
    ("no params", {}),
    ("q=ab", {"q": "ab"}),
    ("search=ab", {"search": "ab"}),
    ("word=ab", {"word": "ab"}),
    ("term=ab", {"term": "ab"}),
    ("q=a", {"q": "a"}),
    ("query=ab", {"query": "ab"}),
    ("page=1", {"page": 1}),
    ("page=1&per_page=500", {"page": 1, "per_page": 500}),
    ("from=0&to=3", {"from": 0, "to": 3}),
    ("from=0", {"from": 0}),
    ("lang=kmr", {"lang": "kmr"}),
    ("lang_pair=0_3", {"lang_pair": "0_3"}),
    ("locale=kmr", {"locale": "kmr"}),
]

session = requests.Session()
session.headers.update(headers)

for label, params in tests:
    url = BASE + "/ferheng/search"
    try:
        r = session.get(url, params=params, timeout=30)
        print(f"\n=== {label} ===")
        print("URL:", r.url)
        print("STATUS:", r.status_code)
        ct = r.headers.get("content-type", "")
        print("CT:", ct)
        txt = r.text
        print("LEN:", len(txt))
        if "json" in ct.lower():
            try:
                data = r.json()
                print("KEYS:", list(data.keys()) if isinstance(data, dict) else f"list of {len(data)}")
                if isinstance(data, dict):
                    for k, v in data.items():
                        if isinstance(v, list):
                            print(f"  {k}: list[{len(v)}]", (v[:1] if v else "empty"))
                        elif isinstance(v, dict):
                            print(f"  {k}: dict keys={list(v.keys())}")
                        else:
                            print(f"  {k}: {v!r}"[:200])
                elif isinstance(data, list):
                    print("first item keys:", list(data[0].keys()) if data else "empty")
            except Exception as e:
                print("JSON parse error:", e)
                print("snippet:", txt[:500])
        else:
            print("snippet:", txt[:500])
    except Exception as e:
        print(f"\n=== {label} === ERROR:", e)
