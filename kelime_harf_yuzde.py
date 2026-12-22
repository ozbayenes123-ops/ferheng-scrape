# -*- coding: utf-8 -*-
import sqlite3

con = sqlite3.connect('ferheng.db')
cur = con.cursor()

# 1) Benzersiz kelime sayisi
cur.execute("SELECT COUNT(DISTINCT word) FROM entries")
print("Benzersiz kelime (simdi):", cur.fetchone()[0], flush=True)

# 2) Kelime tahmini: son eklenen 15k kaydin benzersizlik orani
cur.execute("""
  SELECT COUNT(*), COUNT(DISTINCT word) FROM (
    SELECT word FROM entries ORDER BY scraped_at DESC LIMIT 15000
  )
""")
r = cur.fetchone()
print(f"Son 15k kayit: {r[0]} kayit, {r[1]} benzersiz kelime (oran %{r[1]/r[0]*100:.1f})", flush=True)

# 3) Harf bazinda (ilk harf) eksik prefix dagilimi
cur.execute("""
  SELECT substr(prefix,1,1) AS harf, COUNT(*) FROM progress
  WHERE done=0 GROUP BY harf ORDER BY harf
""")
print("\nHarf bazinda eksik prefix:", flush=True)
for r in cur.fetchall():
    print(f"  {r[0]!r}: {r[1]}", flush=True)

# 4) Harf bazinda toplam prefix dagilimi (done dahil)
cur.execute("""
  SELECT substr(prefix,1,1) AS harf, COUNT(*) FROM progress
  GROUP BY harf ORDER BY harf
""")
toplam = dict(cur.fetchall())
print("\nHarf bazinda toplam prefix:", flush=True)
for r in sorted(toplam.items()):
    print(f"  {r[0]!r}: {r[1]}", flush=True)

con.close()
