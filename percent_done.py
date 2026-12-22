# -*- coding: utf-8 -*-
import sqlite3

con = sqlite3.connect('ferheng.db')
cur = con.cursor()

# Baslangicta (09.08 gün sonu, ilk tespit): 2509 eksik prefix, 3.382.704 eksik kayit
BASLANGIC_EKSIK = 3382704
BASLANGIC_PREFIX = 2509

cur.execute("SELECT COUNT(*), COALESCE(SUM(total_count-returned),0) FROM progress WHERE done=0")
n, eksik = cur.fetchone()

cur.execute("SELECT COUNT(*) FROM entries")
kayit = cur.fetchone()[0]

tamam_pct_kayit = (1 - eksik / BASLANGIC_EKSIK) * 100 if BASLANGIC_EKSIK else 100
tamam_pct_prefix = (1 - n / BASLANGIC_PREFIX) * 100 if BASLANGIC_PREFIX else 100

print(f"Eksik prefix (done=0):      {n} / {BASLANGIC_PREFIX}", flush=True)
print(f"Eksik kayit (tc-returned):  {eksik:,} / {BASLANGIC_EKSIK:,}", flush=True)
print(f"Toplam kayit:               {kayit:,}", flush=True)
print(f"--> Prefix bazinda: %{tamam_pct_prefix:.1f} tamamlandi", flush=True)
print(f"--> Kayit bazinda:  %{tamam_pct_kayit:.1f} tamamlandi", flush=True)
con.close()
