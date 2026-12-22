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

# Test empty query and single letter to understand totalCount & maxResults
tests = [
    ("query empty", {"query": ""}),
    ("query=a", {"query": "a"}),
    ("query=e", {"query": "e"}),
    ("query=ae", {"query": "ae"}),
    ("query=a&page=2", {"query": "a", "page": 2}),
    ("query=a&page=1", {"query": "a", "page": 1}),
    ("query=a&page=0", {"query": "a", "page": 0}),
]
for label, params in tests:
    r = session.get(BASE + "/ferheng/search", params=params, timeout=30)
    print(f"\n=== {label} ===")
    print("URL:", r.url, "STATUS:", r.status_code, "LEN:", len(r.text))
    data = r.json()
    result = data.get("result", {})
    results = result.get("results", [])
    tc = result.get("totalCount")
    print("totalCount:", tc, "results_len:", len(results))
    if results:
        print("first result keys:", list(results[0].keys()))
        print("first result:", json.dumps(results[0], ensure_ascii=False)[:800])
        print("last result id/word:", results[-1].get("id"), results[-1].get("word"))
    else:
        print("FULL response:", json.dumps(data, ensure_ascii=False)[:300])
