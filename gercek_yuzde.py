# -*- coding: utf-8 -*-
import sqlite3

con = sqlite3.connect('ferheng.db')
cur = con.cursor()

# 1) Sitedeki gercek toplam kayit: 2 harflik prefix'lerin totalCount toplami
cur.execute("SELECT COUNT(*), COALESCE(SUM(total_count),0) FROM progress WHERE length(prefix)=2")
n2, toplam2 = cur.fetchone()
print(f"2 harflik prefix sayisi: {n2}", flush=True)
print(f"2 harflik totalCount TOPLAMI (site toplami): {toplam2:,}", flush=True)

# 2) Mevcut benzersiz kayit (id)
cur.execute("SELECT COUNT(*), COUNT(DISTINCT id) FROM entries")
t, uid = cur.fetchone()
print(f"entries toplam: {t:,} | benzersiz id: {uid:,}", flush=True)

# 3) Gercek tamamlanma yuzdesi
print(f"\n>>> GERCEK TAMAMLANMA: %{uid/toplam2*100:.1f} (eksik {toplam2-uid:,} kayit)", flush=True)

# 4) Benzersiz kelime sayisi ve tahmini son kelime
cur.execute("SELECT COUNT(DISTINCT word) FROM entries")
kelime = cur.fetchone()[0]
print(f"Benzersiz kelime: {kelime:,}", flush=True)

# 5) Dil cifti bazinda: 2 harflik totalCount'lar var mi? (progress'te pair tek: herziman)
#    entries'ten dil cifti dagilimi
cur.execute("SELECT from_lang, to_lang, COUNT(*) FROM entries GROUP BY from_lang, to_lang ORDER BY COUNT(*) DESC")
print("\nDil cifti dagilimi (mevcut):", flush=True)
for f, t, c in cur.fetchall():
    print(f"  {f} -> {t}: {c:,}", flush=True)

con.close()
