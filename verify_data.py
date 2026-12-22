# -*- coding: utf-8 -*-
"""Verilerin gercekten DB'ye kaydedildigini dogrula."""
import sqlite3, json

conn = sqlite3.connect("ferheng.db")
conn.row_factory = sqlite3.Row

print("="*60)
print("1) ENTRIES TABLOSU - DOLULUK KONTROLU")
print("="*60)
toplam = conn.execute("SELECT COUNT(*) FROM entries").fetchone()[0]
content_dolu = conn.execute("SELECT COUNT(*) FROM entries WHERE content IS NOT NULL AND content!=''").fetchone()[0]
raw_dolu = conn.execute("SELECT COUNT(*) FROM entries WHERE raw IS NOT NULL AND raw!=''").fetchone()[0]
word_dolu = conn.execute("SELECT COUNT(*) FROM entries WHERE word IS NOT NULL AND word!=''").fetchone()[0]
url_dolu = conn.execute("SELECT COUNT(*) FROM entries WHERE url IS NOT NULL AND url!=''").fetchone()[0]
print(f"  Toplam satir:        {toplam}")
print(f"  content dolu:        {content_dolu}  ({100*content_dolu//max(toplam,1)}%)")
print(f"  raw (ham JSON) dolu: {raw_dolu}  ({100*raw_dolu//max(toplam,1)}%)")
print(f"  word dolu:           {word_dolu}  ({100*word_dolu//max(toplam,1)}%)")
print(f"  url (slug) dolu:     {url_dolu}  ({100*url_dolu//max(toplam,1)}%)")

print()
print("="*60)
print("2) PROGRESS TABLOSU")
print("="*60)
p = conn.execute("SELECT COUNT(*) FROM progress").fetchone()[0]
print(f"  Taranmis prefix: {p}")

print()
print("="*60)
print("3) ORNEK 3 KAYIT (gercek veri)")
print("="*60)
for row in conn.execute("SELECT id, word, from_lang, to_lang, url, substr(content,1,80) as cont_kis, substr(raw,1,120) as raw_kis FROM entries LIMIT 3"):
    print(f"  id={row['id']}  word={row['word']!r}  from={row['from_lang']} to={row['to_lang']}")
    print(f"    url={row['url']!r}")
    print(f"    content(80)={row['cont_kis']!r}")
    print(f"    raw(120)={row['raw_kis']!r}")
    print()

print("="*60)
print("4) TEKRAR VAR MI? (id bazinda benzersizlik)")
print("="*60)
uniq_id = conn.execute("SELECT COUNT(DISTINCT id) FROM entries").fetchone()[0]
print(f"  Toplam satir: {toplam}  |  Benzersiz id: {uniq_id}  ->  tekrar: {toplam - uniq_id}")

print()
print("="*60)
print("5) RAW JSON GERCEKTEN PARSE EDILEBILIYOR MU?")
print("="*60)
ok, fail = 0, 0
for r in conn.execute("SELECT raw FROM entries WHERE raw IS NOT NULL AND raw!='' LIMIT 100"):
    try:
        d = json.loads(r["raw"])
        if "id" in d and "word" in d:
            ok += 1
        else:
            fail += 1
    except Exception:
        fail += 1
print(f"  100 ornekten: parse OK={ok}  hatali={fail}")

print()
print("="*60)
print("6) DB DOSYA BUYUKLUGU")
print("="*60)
import os
print(f"  ferheng.db: {os.path.getsize('ferheng.db')} byte ({os.path.getsize('ferheng.db')//1024} KB)")

conn.close()
print()
print("DOGRLAMA TAMAM")
