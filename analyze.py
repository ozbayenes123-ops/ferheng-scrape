# -*- coding: utf-8 -*-
import requests
from bs4 import BeautifulSoup
import sys

URL = "https://tirsik.net/index.php/ferheng"

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Accept-Language": "ku,tr,en;q=0.9",
}

resp = requests.get(URL, headers=headers, timeout=30)
resp.encoding = "utf-8"
print("STATUS:", resp.status_code)
print("LENGTH:", len(resp.text))

# Save raw HTML
with open("ferheng_raw.html", "w", encoding="utf-8") as f:
    f.write(resp.text)

soup = BeautifulSoup(resp.text, "lxml")

print("\n=== TITLE ===")
print(soup.title.string if soup.title else "no title")

print("\n=== ALL LINKS (unique, first 80) ===")
links = []
for a in soup.find_all("a", href=True):
    links.append((a.get_text(strip=True), a["href"]))
seen = set()
count = 0
for txt, href in links:
    key = href
    if key in seen:
        continue
    seen.add(key)
    print(repr(txt), "->", href)
    count += 1
    if count >= 80:
        break
print("TOTAL unique links:", len(seen))

print("\n=== FORMS ===")
for form in soup.find_all("form"):
    print("action:", form.get("action"), "method:", form.get("method"))
    for inp in form.find_all(["input", "select", "textarea", "button"]):
        print("  ", inp.name, inp.get("name"), inp.get("type"), inp.get("value"))

print("\n=== HEADINGS ===")
for h in soup.find_all(["h1","h2","h3","h4"]):
    print(h.name, ":", h.get_text(strip=True))

print("\n=== TABLES ===")
print("num tables:", len(soup.find_all("table")))

print("\n=== BODY TEXT SNIPPET (first 2000 chars) ===")
body = soup.body
if body:
    txt = body.get_text(" | ", strip=True)
    print(txt[:2000])
