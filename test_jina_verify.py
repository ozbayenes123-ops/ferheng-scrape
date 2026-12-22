# -*- coding: utf-8 -*-
"""Jina AI Reader ile ferheng/search - veri butunlugunu dogrula.
Karsilastirma: dogrudan API vs Jina -> ayni kayitlar geliyor mu?"""
import requests, json, time

BASE = "https://tirsik.net/index.php"
JINA = "https://r.jina.ai/"
hdr = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                     "(KHTML, like Gecko) Chrome/120.0 Safari/537.36",
       "Accept": "application/json, text/plain, */*",
       "Accept-Language": "ku,tr,en;q=0.9", "Referer": BASE + "/ferheng"}

def extract_result(data):
    result = data.get("result", {})
    results = result.get("results", {})
    tc = result.get("totalCount") or 0
    flat = []
    if isinstance(results, dict):
        for v in results.values(): flat.extend(v)
    elif isinstance(results, list): flat = results
    return tc, flat

def direct(query):
    r = requests.get(BASE + "/ferheng/search", params={"query": query, "pair": "herziman"},
                     headers=hdr, timeout=20)
    tc, flat = extract_result(r.json())
    ids = sorted([x.get("id") for x in flat])
    return tc, ids, flat

def jina(query):
    target = f"{BASE}/ferheng/search?query={query}&pair=herziman"
    r = requests.get(JINA + target, headers={"Accept": "application/json"}, timeout=30)
    env = r.json()
    content_str = env.get("data", {}).get("content", "")
    inner = json.loads(content_str)
    tc, flat = extract_result(inner)
    ids = sorted([x.get("id") for x in flat])
    return tc, ids, flat

print("=== KARSILASTIRMA: dogrudan vs Jina ===")
for q in ["ab", "be"]:
    tc1, ids1, flat1 = direct(q)
    print(f"[{q}] DOGRUDAN: totalCount={tc1} kayit={len(ids1)}")
    time.sleep(1)
    tc2, ids2, flat2 = jina(q)
    print(f"[{q}] JINA:     totalCount={tc2} kayit={len(ids2)}")
    ayni = ids1 == ids2
    print(f"[{q}] id listesi ayni mi? {ayni}")
    if not ayni:
        s1, s2 = set(ids1), set(ids2)
        print(f"  direct'te olup Jina'da olmayan: {len(s1-s2)}")
        print(f"  Jina'da olup direct'te olmayan: {len(s2-s1)}")
    time.sleep(2)

print("\n=== JINA: 500+ prefix testi (be -> bolunmesi gerekir mi?) ===")
tc, ids, flat = jina("be")
print(f"[be] JINA: totalCount={tc} kayit={len(ids)}")
if tc > 500:
    print(f"  -> {tc} > 500, scraper bu prefix'i bolmek zorunda (recursive)")
print("\nDOGRLAMA TAMAM")
