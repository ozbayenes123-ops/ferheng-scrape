# -*- coding: utf-8 -*-
import requests, re, json

base = "https://tirsik.net/build/assets/"
chunks = [
    "PageDictionary-C1GKsjJP.js",
    "PageDictWord-BrAFVP4V.js",
    "dictionary_helpers-Cb8FVDm2.js",
]
headers = {"User-Agent": "Mozilla/5.0"}

for name in chunks:
    url = base + name
    print("\n######", name)
    r = requests.get(url, headers=headers, timeout=60)
    print("status", r.status_code, "len", len(r.text))
    with open(name, "w", encoding="utf-8") as f:
        f.write(r.text)
    js = r.text
    # search for route references
    route_calls = set(re.findall(r'route\(["\']([^"\']+)["\']', js))
    print("route() calls:", route_calls)
    # search for inertia router
    inertia = set(re.findall(r'(?:router|Inertia)\.(?:visit|reload|get|post|put|delete)\(["\']([^"\']+)["\']', js))
    print("inertia calls:", inertia)
    # search for any quoted url-like strings
    urls = set(re.findall(r'["\']([a-zA-Z0-9_\-/\.]*(?:ferheng|peyv|word|dict|search|term|meaning|alphabet|letter|herf|harf)[a-zA-Z0-9_\-/\.]*)["\']', js, re.IGNORECASE))
    print("related strings:", urls)
    # search for query/param keys: page, q, letter, sort, order, perPage, limit, offset
    params = set(re.findall(r'["\']([a-zA-Z]{3,20})["\']\s*:', js))
    interesting = [p for p in params if p.lower() in ("page","q","query","search","letter","alphabet","sort","order","perpage","limit","offset","word","term","type","lang","locale","results","totalcount","maxresults","word_id","title","meaning","definition","slug","id","category","author")]
    print("interesting param keys:", sorted(set(interesting)))
    # Print a readable-ish snippet around 'fetch' or 'axios' or 'get(' 
    for kw in ["fetch(", "axios", ".get(", ".post(", "router.", "Inertia", "visit(", "reload("]:
        idx = js.find(kw)
        if idx != -1:
            print(f"\n--- context of '{kw}' ---")
            print(js[max(0,idx-150):idx+250])
