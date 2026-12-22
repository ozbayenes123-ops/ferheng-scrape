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

# query=ab, herziman -> collect all, check uniqueness
r = session.get(BASE + "/ferheng/search", params={"query":"ab","pair":"herziman"}, timeout=30)
data = r.json()
result = data["result"]
flat = []
for k, v in result["results"].items():
    flat.extend(v)
print("total:", len(flat), "totalCount:", result["totalCount"])
print("unique ids:", len(set(x["id"] for x in flat)))
print("unique (word,from,to):", len(set((x["word"],x["from"],x["to"]) for x in flat)))
print("sample:", json.dumps(flat[0], ensure_ascii=False)[:300])
time.sleep(0.5)

# slug endpoint
slug = flat[0]["url"]
print("\nSLUG:", slug)
r2 = session.get(BASE + f"/ferheng/{slug}", timeout=30, headers={"Accept":"text/html,*/*"})
print("status:", r2.status_code, "len:", len(r2.text))
m = re.search(r'<div id="app" data-page="([^"]*)"', r2.text)
if m:
    d = json.loads(html.unescape(m.group(1)))
    pd = d.get("props",{}).get("pageData",{})
    print("component:", d.get("component"))
    res = pd.get("results")
    print("results is", type(res).__name__, "len:", len(res) if isinstance(res,list) else "n/a")
    if isinstance(res, list) and res:
        print("first keys:", list(res[0].keys()))
        print("first:", json.dumps(res[0], ensure_ascii=False)[:500])
    print("totalCount:", pd.get("totalCount"))
    print("word:", pd.get("word"))
