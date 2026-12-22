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
session = requests.Session()
session.headers.update(headers)

# 1) Inspect structure of results carefully
r = session.get(BASE + "/ferheng/search", params={"query": "ab"}, timeout=30)
data = r.json()
result = data["result"]
results = result["results"]
print("type(results):", type(results).__name__)
print("totalCount:", result["totalCount"])
if isinstance(results, dict):
    print("results is DICT, keys:", list(results.keys())[:20])
    for k, v in list(results.items())[:3]:
        print(f"  key={k!r} -> type={type(v).__name__}")
        if isinstance(v, list):
            print(f"     list len {len(v)}, first:", json.dumps(v[0], ensure_ascii=False)[:500] if v else "empty")
        elif isinstance(v, dict):
            print(f"     dict keys: {list(v.keys())}")
            print(f"     value: {json.dumps(v, ensure_ascii=False)[:500]}")
        else:
            print(f"     value: {v!r}"[:300])
elif isinstance(results, list):
    print("results is LIST, len:", len(results))
    print("first:", json.dumps(results[0], ensure_ascii=False)[:800] if results else "empty")
