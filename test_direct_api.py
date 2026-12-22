# -*- coding: utf-8 -*-
"""Geçici: direkt API'nin banlı olup olmadığını test et."""
import requests

BASE = "https://tirsik.net/index.php"
s = requests.Session()
s.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "ku,tr,en;q=0.9",
    "Referer": BASE + "/ferheng",
})
try:
    r = s.get(BASE + "/ferheng/search", params={"query": "aa", "pair": "herziman"}, timeout=45)
    print("STATUS:", r.status_code)
    data = r.json()
    res = data.get("result", {})
    print("totalCount:", res.get("totalCount"))
    print("SONUC: DIREKT API CALISIYOR")
except requests.ConnectTimeout:
    print("SONUC: ConnectTimeout - BAN DEVAM EDIYOR")
except requests.ConnectionError as e:
    print("SONUC: ConnectionError - BAN DEVAM EDIYOR (%s)" % type(e).__name__)
except Exception as e:
    print("SONUC: Beklenmeyen %s: %s" % (type(e).__name__, e))
