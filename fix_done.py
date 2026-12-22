# -*- coding: utf-8 -*-
import sqlite3, sys

DB='ferheng.db'
con=sqlite3.connect(DB, timeout=30)
cur=con.cursor()

# Eksik kalan tum prefix'leri done=0 yap (total_count > returned)
# - done=0 zaten olanlar dahil; done=1 ama eksik (MAX_DEPTH kalintisi) da dahil
cur.execute("UPDATE progress SET done=0, done_at=NULL WHERE total_count > returned")
print("done=0 yapilan prefix:", cur.rowcount, flush=True)

# Claim tablosundaki sahipsiz (stale) claim'leri temizle
cur.execute("DELETE FROM claim")
print("claim tablosu temizlendi", flush=True)

con.commit()
con.close()
print("OK", flush=True)
