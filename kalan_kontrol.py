# -*- coding: utf-8 -*-
import sqlite3

con = sqlite3.connect('ferheng.db')
cur = con.cursor()

cur.execute("SELECT COUNT(*), COALESCE(SUM(total_count-returned),0) FROM progress WHERE done=0")
print("done=0:", cur.fetchone(), flush=True)

# MAX_DEPTH'te done=1 isaretlenmis ama eksik kalanlar (tc>returned)
cur.execute("SELECT COUNT(*), COALESCE(SUM(total_count-returned),0) FROM progress WHERE done=1 AND total_count>returned")
print("done=1 ama eksik (MAX_DEPTH kalintisi):", cur.fetchone(), flush=True)

# Bu eksiklerin ornekleri
cur.execute("SELECT prefix, total_count, returned FROM progress WHERE done=1 AND total_count>returned ORDER BY total_count DESC LIMIT 10")
for r in cur.fetchall():
    print(f"  {r[0]!r}: tc={r[1]} ret={r[2]} (eksik {r[1]-r[2]})", flush=True)

# Claim tablosu temiz mi?
cur.execute("SELECT COUNT(*) FROM claim")
print("claim:", cur.fetchone()[0], flush=True)

con.close()
