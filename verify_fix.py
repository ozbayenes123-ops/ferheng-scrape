# -*- coding: utf-8 -*-
import sqlite3
con=sqlite3.connect('ferheng.db')
cur=con.cursor()
cur.execute("SELECT COUNT(*) FROM progress WHERE done=0")
print("done=0 kalan:", cur.fetchone()[0], flush=True)
cur.execute("SELECT prefix, total_count, returned, done FROM progress WHERE prefix='xew'")
print("xew:", cur.fetchone(), flush=True)
# Ornek done=0 3-4 harfli prefixler
cur.execute("SELECT prefix, total_count, returned FROM progress WHERE done=0 AND length(prefix)>=3 ORDER BY total_count DESC LIMIT 8")
print("3+ harf done=0 ornekleri:", flush=True)
for r in cur.fetchall():
    print("  ", repr(r[0]), r[1], r[2], flush=True)
con.close()
