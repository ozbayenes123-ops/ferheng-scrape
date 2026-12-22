# -*- coding: utf-8 -*-
import requests, json, re, html, time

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

def search(query, pair="herziman", retries=3):
    params = {"query": query, "pair": pair}
    for attempt in range(retries):
        try:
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
            time.sleep(0.6)
            return tc, total_returned, flat
        except Exception as e:
            print(f"  retry {attempt+1} for {query}/{pair}: {type(e).__name__}")
            time.sleep(3 * (attempt + 1))
    return None, None, []

# id uniqueness check (query=ab, herziman)
print("=== id uniqueness check (query=ab, herziman) ===")
tc, n, flat = search("ab", "herziman")
print("total results:", len(flat), "totalCount:", tc)
ids = [r.get("id") for r in flat]
print("unique ids:", len(set(ids)))
tuples = [(r.get("word"), r.get("from"), r.get("to")) for r in flat]
print("unique (word,from,to):", len(set(tuples)))
print("unique words:", len(set(r.get("word") for r in flat)))
print("unique urls(slugs):", len(set(r.get("url") for r in flat)))
if flat:
    print("sample result:", json.dumps(flat[0], ensure_ascii=False)[:400])

# slug endpoint test
print("\n=== page.dictionary.word (slug) endpoint ===")
slug = flat[0].get("url") if flat else "abagne"
print("testing slug:", slug)
r = session.get(BASE + f"/ferheng/{slug}", timeout=30, headers={**headers, "Accept":"text/html,*/*"})
print("status:", r.status_code, "ct:", r.headers.get("content-type"), "len:", len(r.text))
m = re.search(r'<div id="app" data-page="([^"]*)"', r.text)
if m:
    data = json.loads(html.unescape(m.group(1)))
    print("Inertia component:", data.get("component"))
    props = data.get("props", {})
    pd = props.get("pageData", {})
    print("pageData keys:", list(pd.keys()))
    print("results type:", type(pd.get("results")).__name__)
    res = pd.get("results")
    if isinstance(res, list):
        print("results count:", len(res))
        if res:
            print("first result keys:", list(res[0].keys()))
            print("first result:", json.dumps(res[0], ensure_ascii=False)[:600])
    print("totalCount:", pd.get("totalCount"))
    print("word:", pd.get("word"))
