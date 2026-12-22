# -*- coding: utf-8 -*-
import requests, json, itertools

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

LANGS = {0:"kurmanci",1:"zazaki",2:"sorani",3:"tirki",4:"ingilizi",5:"elmani",6:"rusi",7:"koreyi",8:"esperanto"}

def search(query, pair="herziman"):
    params = {"query": query, "pair": pair}
    r = session.get(BASE + "/ferheng/search", params=params, timeout=30)
    data = r.json()
    result = data.get("result", {})
    results = result.get("results", {})
    tc = result.get("totalCount")
    if isinstance(results, dict):
        total_returned = sum(len(v) for v in results.values())
    else:
        total_returned = len(results)
    return tc, total_returned, results, len(r.text)

print("=== Test pair parameter ===")
# Test herziman vs specific pairs for query=ab
for pair in ["herziman", "0-0", "0-1", "0-3", "0-4", "0-5", "1-3", "2-0", "3-0", "3-1", "4-0"]:
    tc, n, results, ln = search("ab", pair)
    print(f"pair={pair:9} totalCount={tc:5} returned={n:5} bytes={ln}")

# Test all possible pairs for query=ab to find which pairs exist
print("\n=== All possible language pairs for query=ab ===")
total_all = 0
existing_pairs = []
for a, b in itertools.product(range(9), range(9)):
    tc, n, results, ln = search("ab", f"{a}-{b}")
    if tc > 0 or n > 0:
        existing_pairs.append((f"{a}-{b}", tc, n, ln))
        total_all += n
        print(f"pair={a}-{b} ({LANGS[a]}->{LANGS[b]}) totalCount={tc:5} returned={n:5} bytes={ln}")
print(f"\nTotal returned across all pairs: {total_all}")
print("Existing pairs:", [p[0] for p in existing_pairs])

# Test if shorter queries return everything in one shot
print("\n=== 3-letter queries (smaller result sets) ===")
for q in ["aba","abc","abd","abe","zzz","xyz","qqq"]:
    tc, n, results, ln = search(q, "herziman")
    print(f"query={q!r:5} pair=herziman totalCount={tc:5} returned={n:5} bytes={ln}")
