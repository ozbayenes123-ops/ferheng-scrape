# -*- coding: utf-8 -*-
"""Bizim tirsik.net DB'sinin yapisi ve ornek veri - GitHub projesiyle karsilastirma icin."""
import sqlite3
conn = sqlite3.connect("ferheng.db")
conn.row_factory = sqlite3.Row

print("="*60)
print("BIZIM VERI (tirsik.net) - DIL CIFTI DAGILIMI")
print("="*60)
for r in conn.execute("SELECT pair_key, COUNT(*) c FROM entries GROUP BY pair_key ORDER BY c DESC"):
    print(f"  {r['pair_key']:6}: {r['c']}")

print()
print("="*60)
print("BIZIM VERI - KURMANCI KAYNAKLI ORNEKLER (from=0)")
print("="*60)
for r in conn.execute("SELECT word, from_lang, to_lang, content FROM entries WHERE from_lang=0 LIMIT 5"):
    print(f"  word={r['word']!r} from={r['from_lang']} to={r['to_lang']}")
    print(f"    content={r['content'][:150]!r}")
    print()

print("="*60)
print("BIZIM VERI - TIRKI->KURMANCI ORNEKLER (en yogun cift)")
print("="*60)
for r in conn.execute("SELECT word, content FROM entries WHERE from_lang=3 AND to_lang=0 LIMIT 5"):
    print(f"  word={r['word']!r} -> {r['content'][:120]!r}")

print()
print("="*60)
print("BIZIM VERI - HAM JSON (raw) yapisi")
print("="*60)
r = conn.execute("SELECT raw FROM entries LIMIT 1").fetchone()
print(f"  {r['raw'][:400]}")

conn.close()
