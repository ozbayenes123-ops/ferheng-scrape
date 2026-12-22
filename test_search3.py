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

def do_search(query, **extra):
    params = {"query": query}
    params.update(extra)
    r = session.get(BASE + "/ferheng/search", params=params, timeout=30)
    data = r.json()
    result = data.get("result", {})
    results = result.get("results", [])
    tc = result.get("totalCount")
    # results might be dict or list
    if isinstance(results, dict):
        n = len(results)
    else:
        n = len(results)
    return tc, n, results, len(r.text)

# Understand min length & matching behavior
print("=== single & double letter behavior ===")
for q in ["a","b","c","d","ab","ac","ad","ba","ab "," ab"]:
    tc, n, results, ln = do_search(q)
    print(f"query={q!r:8} totalCount={tc} returned={n} bytes={ln}")

print("\n=== 2-letter combos (sample) ===")
import itertools, string
letters = "abcçdeéêfghiîijklmnoôpqrstuûüvwxyz"
combos = ["aa","ab","ac","ad","ae","af","ag","ah","ai","aj","ak","al","am","an","ao","ap","aq","ar","as","at","au","av","aw","ax","ay","az"]
for q in combos:
    tc, n, results, ln = do_search(q)
    print(f"query={q!r:5} totalCount={tc:5} returned={n:5} bytes={ln}")

print("\n=== examine result structure (query=ab) ===")
tc, n, results, ln = do_search("ab")
print("totalCount:", tc, "returned:", n)
if isinstance(results, list) and results:
    print("first item:", json.dumps(results[0], ensure_ascii=False)[:1000])
    print("\nall words returned:")
    for r in results:
        print("  id:", r.get("id"), "word:", r.get("word"), "from:", r.get("from"), "content_len:", len(r.get("content","")))
