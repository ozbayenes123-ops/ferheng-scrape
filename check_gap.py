# -*- coding: utf-8 -*-
"""Kapsamli resume boslugu kontrolu.
Bir prefix tc>500 ise (recursive bolme yapilmali), tum cocuklari taranmis mi?
Eksik cocuk varsa = veri boslugu."""
import sqlite3

ALPHABET = list("abcdefghijklmnopqrstuvwxyz")
MAX_RESULTS = 500
MAX_DEPTH = 8

c = sqlite3.connect("ferheng.db", timeout=10)
c.execute("PRAGMA journal_mode=WAL")

all_progress = c.execute(
    "SELECT prefix, total_count, returned FROM progress WHERE done=1 ORDER BY prefix"
).fetchall()

print(f"Toplam done prefix: {len(all_progress)}")

gaps = []
for prefix, tc, ret in all_progress:
    if tc > MAX_RESULTS and len(prefix) < MAX_DEPTH:
        children = [prefix + ch for ch in ALPHABET]
        done_children = c.execute(
            "SELECT prefix FROM progress WHERE done=1 AND prefix IN ({})".format(
                ",".join("?" * len(children))
            ), children
        ).fetchall()
        done_set = {r[0] for r in done_children}
        missing = [ch for ch in children if ch not in done_set]
        if missing:
            gaps.append((prefix, tc, ret, len(missing), missing))

print(f"\n=== tc>500 ama eksik cocugu olan prefix'ler ({len(gaps)}) ===")
total_missing_children = 0
for prefix, tc, ret, n_missing, missing in gaps:
    show = missing[:8]
    print(f"  {prefix:8} tc={tc:6} ret={ret:4} | eksik cocuk: {n_missing} -> {show}{'...' if len(missing)>8 else ''}")
    total_missing_children += n_missing
print(f"\nToplam eksik cocuk prefix: {total_missing_children}")

if gaps:
    print("\n=== Duzeltme: bu prefix'leri progress'ten sil (cocuklar yeniden taranir) ===")
    for g in gaps:
        print(f"  DELETE FROM progress WHERE prefix='{g[0]}';")

c.close()
