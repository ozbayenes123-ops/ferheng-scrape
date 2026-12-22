# -*- coding: utf-8 -*-
import sqlite3
conn = sqlite3.connect("ferheng.db")
conn.row_factory = sqlite3.Row

print("=== 'abdest' kelimesi bizim DB'de (tirsik.net) ===")
for r in conn.execute("SELECT word, from_lang, to_lang, content FROM entries WHERE word LIKE 'abdest%' LIMIT 5"):
    print(f"  word={r['word']!r} from={r['from_lang']} to={r['to_lang']}")
    print(f"    content={r['content'][:90]!r}")

print()
tek_dilli = conn.execute("SELECT COUNT(*) FROM entries WHERE from_lang=0 AND to_lang=0").fetchone()[0]
ceviri = conn.execute("SELECT COUNT(*) FROM entries WHERE from_lang!=to_lang").fetchone()[0]
print(f"=== Kurmanci->Kurmanci (tek dilli tanim): {tek_dilli} kayit ===")
print(f"=== Ceviri kayitlari (from!=to):          {ceviri} kayit ===")

print()
print("=== Ornek: a-1.json'daki 'abdest' (GitHub/Wiktionary) ===")
print("  word='abdest' pos='noun' pos_title='Navdêr'")
print("  glosses=['Guhartoyeke avdest.']   <- KURMANCI tanim (tek dilli)")
conn.close()
