# -*- coding: utf-8 -*-
import requests, json, re
from bs4 import BeautifulSoup
import html

URL = "https://tirsik.net/index.php/ferheng"
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Accept-Language": "ku,tr,en;q=0.9",
}
resp = requests.get(URL, headers=headers, timeout=30)
resp.encoding = "utf-8"
soup = BeautifulSoup(resp.text, "lxml")

# Extract data-page JSON from div#app
app_div = soup.find("div", id="app")
if app_div and app_div.has_attr("data-page"):
    raw = app_div["data-page"]
    decoded = html.unescape(raw)
    data = json.loads(decoded)
    with open("data_page.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("=== data-page component ===")
    print(data.get("component"))
    print("\n=== props keys ===")
    print(list(data.get("props", {}).keys()))
    print("\n=== pageData ===")
    print(json.dumps(data.get("props", {}).get("pageData"), ensure_ascii=False, indent=2))
    print("\n=== url ===", data.get("url"))
else:
    print("NO data-page attribute found")

# Extract Ziggy routes
m = re.search(r'const Ziggy\s*=\s*(\{.*?\});\s*</script>', resp.text, re.DOTALL)
if m:
    ziggy_raw = m.group(1)
    try:
        ziggy = json.loads(ziggy_raw)
        with open("ziggy_routes.json", "w", encoding="utf-8") as f:
            json.dump(ziggy, f, ensure_ascii=False, indent=2)
        print("\n=== Ziggy base url ===", ziggy.get("url"))
        print("\n=== ALL ROUTES ===")
        routes = ziggy.get("routes", {})
        for name, info in routes.items():
            methods = info.get("methods", [])
            uri = info.get("uri", "")
            # Filter for dictionary/ferheng/api related
            if any(kw in name.lower() or kw in uri.lower() for kw in ["dict","ferheng","word","term","meaning","search","api","peyv","bêje","söz"]):
                print(f"{name}: {uri} [{','.join(methods)}]")
        print("\n=== ALL ROUTES (full list) ===")
        for name, info in routes.items():
            methods = info.get("methods", [])
            uri = info.get("uri", "")
            print(f"{name}: {uri} [{','.join(methods)}]")
    except json.JSONDecodeError as e:
        print("JSONDecodeError for ziggy:", e)
        # Save raw for inspection
        with open("ziggy_raw.txt", "w", encoding="utf-8") as f:
            f.write(ziggy_raw)
        print("Saved raw ziggy to ziggy_raw.txt")
else:
    print("Ziggy routes not found in page")

# List JS asset files
print("\n=== JS ASSETS ===")
for sc in soup.find_all("script", src=True):
    print(sc["src"])
