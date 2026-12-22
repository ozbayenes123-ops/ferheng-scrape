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

def search_raw(query, pair="herziman", **extra):
    params = {"query": query, "pair": pair}
    params.update(extra)
    r = session.get(BASE + "/ferheng/search", params=params, timeout=30)
    return r

# Show the 33-byte empty response
r = search_raw("ab", "0-0")
print("pair=0-0 raw:", repr(r.text), "status:", r.status_code)

# Try language NAME pairs
print("\n=== language name pairs ===")
for pair in ["kurmanci-kurmanci", "kurmanci-zazaki", "kurmanci-tirki", "kurmanci-ingilizi",
             "zazaki-tirki", "kurmanci-sorani", "kurmanci", "herziman",
             "kurmanci-elmani", "tirki-kurmanci", "ingilizi-kurmanci"]:
    r = search_raw("ab", pair)
    try:
        data = r.json()
        result = data.get("result", {})
        results = result.get("results", {})
        tc = result.get("totalCount")
        if isinstance(results, dict):
            n = sum(len(v) for v in results.values())
        else:
            n = len(results)
        print(f"pair={pair:25} totalCount={tc} returned={n} bytes={len(r.text)}")
    except Exception as e:
        print(f"pair={pair:25} status={r.status_code} bytes={len(r.text)} err={e} body={r.text[:100]}")

# Now check what 'herziman' returns - is 500 the max?
print("\n=== herziman limit check ===")
r = search_raw("ab", "herziman")
data = r.json()
result = data["result"]
results = result["results"]
tc = result["totalCount"]
print("totalCount:", tc)
print("result dict keys:", list(results.keys()))
for k, v in results.items():
    print(f"  pair {k}: {len(v)} results")
total = sum(len(v) for v in results.values())
print("total returned:", total, "(limit seems to be", total, ")")

# Check if there's pagination/offset param
print("\n=== try offset/skip/limit/start/page params ===")
for param in ["offset", "skip", "start", "limit", "page", "per_page", "from", "to", "cursor", "index"]:
    r = search_raw("ab", "herziman", **{param: 500})
    data = r.json()
    result = data.get("result", {})
    results = result.get("results", {})
    n = sum(len(v) for v in results.values()) if isinstance(results, dict) else len(results)
    print(f"{param}=500: returned={n} bytes={len(r.text)}")
