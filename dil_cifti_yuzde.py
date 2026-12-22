# -*- coding: utf-8 -*-
import sqlite3

LANGS = {0:"kurmanci",1:"zazaki",2:"sorani",3:"tirki",4:"ingilizi",
         5:"elmani",6:"rusi",7:"koreyi",8:"esperanto"}

con = sqlite3.connect('ferheng.db')
cur = con.cursor()

# 1) Dil cifti bazinda mevcut kayitlar
print("=== Mevcut dil cifti dagilimi ===", flush=True)
cur.execute("SELECT from_lang, to_lang, COUNT(*) FROM entries GROUP BY from_lang, to_lang ORDER BY COUNT(*) DESC")
mevcut = {}
for f, t, c in cur.fetchall():
    mevcut[(f,t)] = c
    print(f"  {LANGS.get(f)} -> {LANGS.get(t)}: {c:,}", flush=True)

# 2) Son 50k kaydin dil cifti dagilimi (eksik verinin dagilim tahmini)
print("\n=== Son 50k kaydin dil cifti dagilimi ===", flush=True)
cur.execute("""
  SELECT from_lang, to_lang, COUNT(*) FROM (
    SELECT from_lang, to_lang FROM entries ORDER BY scraped_at DESC LIMIT 50000
  ) GROUP BY from_lang, to_lang ORDER BY COUNT(*) DESC
""")
son = {}
for f, t, c in cur.fetchall():
    son[(f,t)] = c
    print(f"  {LANGS.get(f)} -> {LANGS.get(t)}: {c:,}", flush=True)

# 3) Toplam eksik kayit
cur.execute("SELECT COALESCE(SUM(total_count-returned),0) FROM progress WHERE done=0")
eksik_toplam = cur.fetchone()[0]
print(f"\nToplam eksik kayit (done=0): {eksik_toplam:,}", flush=True)

# 4) Eksikleri son 50k dagilimina gore dageit -> dil cifti bazinda yuzde
print("\n=== Tahmini dil cifti bazinda yuzde (eksikler son dagilima gore dagitildi) ===", flush=True)
son_toplam = sum(son.values())
for (f,t), c in sorted(son.items(), key=lambda x: -x[1]):
    oran = c / son_toplam
    tahmini_eksik = eksik_toplam * oran
    tahmini_toplam = mevcut.get((f,t),0) + tahmini_eksik
    yuzde = mevcut.get((f,t),0) / tahmini_toplam * 100 if tahmini_toplam else 0
    print(f"  {LANGS.get(f)} -> {LANGS.get(t)}: %{yuzde:.1f} (mevcut {mevcut.get((f,t),0):,} / tahmini {tahmini_toplam:,.0f})", flush=True)

con.close()
