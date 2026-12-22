# -*- coding: utf-8 -*-
import sqlite3
con=sqlite3.connect('ferheng.db')
cur=con.cursor()
# done=0 olan kucuk eksik prefix'ler (az istekte tamamlanir)
cur.execute("SELECT prefix, total_count, returned FROM progress WHERE done=0 AND total_count<=1200 ORDER BY total_count LIMIT 10")
for r in cur.fetchall():
    print(f"  {r[0]!r}: tc={r[1]} ret={r[2]} (eksik {r[1]-r[2]})", flush=True)
con.close()
