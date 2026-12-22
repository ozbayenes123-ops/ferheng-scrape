# -*- coding: utf-8 -*-
import requests, re, os

base = "https://tirsik.net/build/assets/"
files = [
    "https://tirsik.net/build/assets/app-DOZB23Me.js",
    "https://tirsik.net/build/assets/theme_setup-DZvdCfWp.js",
]

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0 Safari/537.36",
}

for url in files:
    print("Downloading", url)
    r = requests.get(url, headers=headers, timeout=60)
    print("status", r.status_code, "len", len(r.text))
    fname = url.split("/")[-1]
    with open(fname, "w", encoding="utf-8") as f:
        f.write(r.text)
    # search for ferheng/dictionary/word/term related endpoints
    kw = re.findall(r'["\'](?:[a-z0-9_\-/]*ferheng[a-z0-9_\-/]*)["\']', r.text, re.IGNORECASE)
    print("ferheng matches:", set(kw))
    kw2 = re.findall(r'["\'](?:[a-z0-9_\-/]*dictionary[a-z0-9_\-/]*)["\']', r.text, re.IGNORECASE)
    print("dictionary matches:", set(kw2))
    kw3 = re.findall(r'route\(["\']([^"\']+)["\']', r.text)
    print("route() calls:", set([x for x in kw3 if 'ferheng' in x.lower() or 'dict' in x.lower() or 'word' in x.lower() or 'search' in x.lower()]))
