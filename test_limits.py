# -*- coding: utf-8 -*-
import requests, json, string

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

def search(query, pair="herziman"):
    params = {"query": query, "pair": pair}
    r = session.get(BASE + "/ferheng/search", params=params, timeout=30)
    data = r.json()
    result = data.get("result", {})
    results = result.get("results", {})
    tc = result.get("totalCount")
    if isinstance(results, dict):
        total_returned = sum(len(v) for v in results.values())
        flat = []
        for k, v in results.items():
            flat.extend(v)
    else:
        total_returned = len(results)
        flat = results
    return tc, total_returned, flat

# Test the densest pair (kurmanci-kurmanci) with common prefixes to find 500+ cases
print("=== kurmanci-kurmanci, find any 2-letter that exceeds 500 ===")
alphabet = "abcdefghijklmnopqrstuvwxêîûç"  # include kurdish letters
exceeded = []
max_seen = 0
for a in alphabet:
    for b in alphabet:
        tc, n, flat = search(f"{a}{b}", "kurmanci-kurmanci")
        if tc and tc > max_seen:
            max_seen = tc
        if tc and tc > 400:
            print(f"  {a}{b}: totalCount={tc} returned={n}")
            if tc >= 500:
                exceeded.append((f"{a}{b}", tc, n))
print(f"Max totalCount seen in kurmanci-kurmanci (2-letter): {max_seen}")
print(f"Pairs at/over 500: {exceeded}")

# Test id uniqueness: are ids unique per (word, from, to)?
print("\n=== id uniqueness check (query=ab, herziman) ===")
tc, n, flat = search("ab", "herziman")
print("total results:", len(flat))
ids = [r.get("id") for r in flat]
print("unique ids:", len(set(ids)))
# Check (word, from, to) tuples
tuples = [(r.get("word"), r.get("from"), r.get("to")) for r in flat]
print("unique (word,from,to):", len(set(tuples)))
print("unique words:", len(set(r.get("word") for r in flat)))
print("unique urls(slugs):", len(set(r.get("url") for r in flat)))

# Test page.dictionary.word endpoint
print("\n=== page.dictionary.word (slug) endpoint ===")
# get a slug from results
slug = flat[0].get("url") if flat else "abagne"
print("testing slug:", slug)
r = session.get(BASE + f"/ferheng/{slug}", headers={"Accept":"application/json, text/plain, */*"}, timeout=30)
print("status:", r.status_code, "ct:", r.headers.get("content-type"), "len:", len(r.text))
if "json" in r.headers.get("content-type","").lower() or r.text.strip().startswith("{"):
    try:
        d = r.json()
        print("keys:", list(d.keys()) if isinstance(d, dict) else type(d))
        if isinstance(d, dict):
            for k,v in d.items():
                print(f"  {k}: {type(v).__name__}", (list(v.keys()) if isinstance(v,dict) else (len(v) if isinstance(v,list) else v)))
    except Exception as e:
        print("json err:", e, r.text[:300])
else:
    # It's an Inertia page - extract data-page
    import re, html
    m = re.search(r'<div id="app" data-page="([^"]*)"', r.text)
    if m:
        data = json.loads(html.unescape(m.group(1)))
        print("Inertia component:", data.get("component"))
        props = data.get("props", {})
        pd = props.get("pageData", {})
        print("pageData keys:", list(pd.keys()))
        print("results count:", len(pd.get("results", [])) if isinstance(pd.get("results"), list) else pd.get("results"))
        print("pageData:", json.dumps(pd, ensure_ascii=False)[:1500])
