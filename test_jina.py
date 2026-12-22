# -*- coding: utf-8 -*-
"""Jina AI Reader (r.jina.ai) ile tirsik.net ferheng/search testi.
Amac: kullanici IP'si banlandiysa, Jina'nin sunuculari uzerinden
ayni JSON API'ye ulasip ulasamayacagimizi gormek."""
import requests, json, time, re

BASE = "https://tirsik.net/index.php"
JINA = "https://r.jina.ai/"

hdr = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "ku,tr,en;q=0.9",
    "Referer": BASE + "/ferheng",
}

def direct_search(query, pair="herziman"):
    try:
        return requests.get(BASE + "/ferheng/search", params={"query": query, "pair": pair},
                            headers=hdr, timeout=30)
    except Exception as e:
        print(f"  [direct] hata: {type(e).__name__}: {e}")
        return None

def jina_search(query, pair="herziman", return_format=None):
    target = f"{BASE}/ferheng/search?query={query}&pair={pair}"
    h = {"Accept": "application/json"}
    if return_format:
        h["X-Return-Format"] = return_format
    try:
        return requests.get(JINA + target, headers=h, timeout=45)
    except Exception as e:
        print(f"  [jina] hata: {type(e).__name__}: {e}")
        return None

def parse_json_from_text(text):
    t = text.strip()
    if t.startswith("{") or t.startswith("["):
        try: return json.loads(t), "raw-json"
        except Exception: pass
    m = re.search(r"```(?:json)?\s*\n?(.*?)```", t, re.DOTALL)
    if m:
        try: return json.loads(m.group(1)), "codeblock-json"
        except Exception: pass
    start = t.find("{")
    if start != -1:
        depth = 0
        for i in range(start, len(t)):
            if t[i] == "{": depth += 1
            elif t[i] == "}":
                depth -= 1
                if depth == 0:
                    try: return json.loads(t[start:i+1]), "brace-extract"
                    except Exception: break
    return None, "none"

def extract_result(data):
    result = data.get("result", {})
    results = result.get("results", {})
    tc = result.get("totalCount") or 0
    if isinstance(results, dict):
        flat = [item for v in results.values() for item in v]
    else:
        flat = results if isinstance(results, list) else []
    return tc, len(flat), flat

def summarize(tc, n, flat, label):
    print(f"  [{label}] totalCount={tc} donen={n} kayit={len(flat)}")
    if flat:
        s = flat[0]
        print(f"    ornek: id={s.get('id')} word={s.get('word')!r} from={s.get('from')} to={s.get('to')}")
        print(f"    keys: {list(s.keys())}")

print("="*70)
print("1) DOGRUDAN API TESTI (kullanici IP'si)")
print("="*70)
r = direct_search("ab")
if r is not None:
    print(f"  status={r.status_code} ct={r.headers.get('content-type')} len={len(r.text)}")
    print(f"  ilk 200 karakter: {r.text[:200]!r}")
    if r.status_code == 200:
        try:
            tc, n, flat = extract_result(r.json())
            summarize(tc, n, flat, "direct")
        except Exception as e:
            print(f"  JSON parse hatasi: {e}")
    else:
        print(f"  -> ban/engelli olabilir (status {r.status_code})")
time.sleep(1)

print("\n" + "="*70)
print("2) JINA AI READER TESTI (varsayilan - markdown doner)")
print("="*70)
r = jina_search("ab")
if r is not None:
    print(f"  status={r.status_code} ct={r.headers.get('content-type')} len={len(r.text)}")
    print(f"  ilk 400 karakter:\n{r.text[:400]}")
    if r.status_code == 200:
        parsed, how = parse_json_from_text(r.text)
        print(f"  JSON ayiklama: {how}")
        if parsed and isinstance(parsed, dict) and "result" in parsed:
            tc, n, flat = extract_result(parsed)
            summarize(tc, n, flat, "jina-default")
time.sleep(2)

print("\n" + "="*70)
print("3) JINA AI READER TESTI (x-return-format: html - ham icerik)")
print("="*70)
r = jina_search("ab", return_format="html")
if r is not None:
    print(f"  status={r.status_code} ct={r.headers.get('content-type')} len={len(r.text)}")
    print(f"  ilk 400 karakter:\n{r.text[:400]}")
    if r.status_code == 200:
        parsed, how = parse_json_from_text(r.text)
        print(f"  JSON ayiklama: {how}")
        if parsed and isinstance(parsed, dict) and "result" in parsed:
            tc, n, flat = extract_result(parsed)
            summarize(tc, n, flat, "jina-html")
time.sleep(2)

print("\n" + "="*70)
print("4) JINA - baska prefix (be) ile teyit")
print("="*70)
r = jina_search("be")
if r is not None:
    print(f"  status={r.status_code} len={len(r.text)}")
    if r.status_code == 200:
        parsed, how = parse_json_from_text(r.text)
        print(f"  JSON ayiklama: {how}")
        if parsed and isinstance(parsed, dict) and "result" in parsed:
            tc, n, flat = extract_result(parsed)
            summarize(tc, n, flat, "jina-be")

print("\n" + "="*70)
print("TEST BITTI")
print("="*70)
