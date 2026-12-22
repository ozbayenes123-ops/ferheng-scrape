# -*- coding: utf-8 -*-
"""Tahmini toplam kelime sayisi:
- progress tablosundaki 'yaprak' prefix'lerin totalCount'unu topla.
- Yaprak = baska hicbir prefix'in on eki degil (yani bolunmemis en alt seviye).
- Boylece parent/child overlap olmadan toplam benzersiz kelime tahmin edilir."""
import sqlite3

conn = sqlite3.connect("ferheng.db")
rows = conn.execute("SELECT prefix, total_count FROM progress").fetchall()
prefixes = {p: tc for p, tc in rows}

# Bir prefix yaprak mi? -> onunla baslayan daha uzun prefix var mi?
pref_list = list(prefixes.keys())
yaprak_total = 0
yaprak_sayi = 0
bolunen_sayi = 0
for p in pref_list:
    tc = prefixes[p]
    # p ile baslayan, p'den uzun baska prefix var mi?
    cocuk_var = any(q != p and q.startswith(p) for q in pref_list)
    if cocuk_var:
        bolunen_sayi += 1  # bu parent, children ile replace edilir
    else:
        yaprak_total += tc
        yaprak_sayi += 1

toplam_prefix = len(pref_list)
print("="*55)
print("TAHMINI TOPLAM KELIME (yaprak prefix toplami)")
print("="*55)
print(f"  Progress'teki prefix:        {toplam_prefix}")
print(f"  Bolunen (parent, dahil degil): {bolunen_sayi}")
print(f"  Yaprak (en alt) prefix:      {yaprak_sayi}")
print(f"  YAPRAK totalCount TOPLAMI:    {yaprak_total:,}  <- tahmini kelime")
print()
# DB'de gercek cekilen
db_kayit = conn.execute("SELECT COUNT(*) FROM entries").fetchone()[0]
db_kelime = conn.execute("SELECT COUNT(DISTINCT word) FROM entries").fetchone()[0]
print("  DB'de cekilen kayit:          ", f"{db_kayit:,}")
print("  DB'de benzersiz kelime:       ", f"{db_kelime:,}")
print()
# Biten 2-harfli ana dallar
iki = [p for p in pref_list if len(p) == 2]
print(f"  Biten 2-harfli ana dal:       {len(iki)} / ~1681")
if len(iki) > 0:
    pct = 100 * len(iki) / 1681
    print(f"  (yuzde ~{pct:.0f}%)")
conn.close()
