# -*- coding: utf-8 -*-
import sqlite3, sys

DB='ferheng.db'
con=sqlite3.connect(DB)
cur=con.cursor()

# 1) tc>returned olan prefix'lerin uzunluk dagilimi
cur.execute("SELECT length(prefix), COUNT(*), SUM(total_count-returned) FROM progress WHERE total_count>returned GROUP BY length(prefix) ORDER BY length(prefix)")
print("== tc>returned prefix'lerin uzunluk dagilimi ==")
for r in cur.fetchall():
    print(f"  uzunluk {r[0]}: {r[1]} prefix, eksik {r[2]} kayit")

# 2) 6 harflik cocuklari done olmayan / tc>500 olan var mi? ornek: 'kirin'
print("\n== 'kirin' 6 harflik cocuklar ==")
cur.execute("SELECT prefix, total_count, returned, done FROM progress WHERE prefix LIKE 'kirin%' AND length(prefix)=6 ORDER BY total_count DESC LIMIT 15")
for r in cur.fetchall():
    print(f"  {r[0]}: tc={r[1]} ret={r[2]} done={r[3]}")

# 3) done=1 ama tc>returned olan 6+ harflik var mi? (MAX_DEPTH=5 oldugundan olmamali)
cur.execute("SELECT COUNT(*) FROM progress WHERE done=1 AND total_count>returned AND length(prefix)>=6")
print("\n6+ harf done=1 tc>ret:", cur.fetchone()[0])

# 4) top agir prefix'ler - bunlar hala 500'de kesiliyor mu?
print("\n== TOP 20 agir prefix (tc>returned, done=1) ==")
cur.execute("SELECT prefix, total_count, returned FROM progress WHERE done=1 AND total_count>returned ORDER BY total_count DESC LIMIT 20")
for r in cur.fetchall():
    print(f"  {r[0]}: tc={r[1]} ret={r[2]} (eksik {r[1]-r[2]})")

con.close()
