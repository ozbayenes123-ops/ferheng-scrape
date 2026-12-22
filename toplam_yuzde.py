# -*- coding: utf-8 -*-
import sqlite3

con = sqlite3.connect('ferheng.db')
cur = con.cursor()

# --- Veriler ---
cur.execute("SELECT COUNT(*) FROM entries")
kayit = cur.fetchone()[0]
cur.execute("SELECT COUNT(DISTINCT word) FROM entries")
kelime = cur.fetchone()[0]
cur.execute("SELECT COUNT(*), COALESCE(SUM(total_count-returned),0) FROM progress WHERE done=0")
n_prefix, eksik_kayit = cur.fetchone()
cur.execute("SELECT COUNT(*) FROM progress")
toplam_prefix = cur.fetchone()[0]

print(f"Toplam kayit (entries):        {kayit:,}", flush=True)
print(f"Benzersiz kelime:              {kelime:,}", flush=True)
print(f"Eksik prefix:                  {n_prefix} / {toplam_prefix}", flush=True)
print(f"Eksik kayit (tc-returned):     {eksik_kayit:,}", flush=True)

# --- 1) Kayit bazinda toplam tamamlanma ---
# Tahmini son toplam kayit: su anki + eksikler (hepsi cekilirse)
tahmini_toplam_kayit = kayit + eksik_kayit
print(f"\nTahmini son toplam kayit:      {tahmini_toplam_kayit:,}", flush=True)
print(f"Kayit bazinda tamamlanma:      %{kayit/tahmini_toplam_kayit*100:.1f}", flush=True)
print(f"Kayit bazinda eksik:           %{eksik_kayit/tahmini_toplam_kayit*100:.1f}", flush=True)

# --- 2) Kelime bazinda ---
# Son eklenen kayitlarin benzersizlik oranindan tahmin
cur.execute("""
  SELECT COUNT(*), COUNT(DISTINCT word) FROM (
    SELECT word FROM entries ORDER BY scraped_at DESC LIMIT 20000
  )
""")
r = cur.fetchone()
yeni_oran = r[1]/r[0] if r[0] else 1
tahmini_yeni_kelime = eksik_kayit * yeni_oran
tahmini_toplam_kelime = kelime + tahmini_yeni_kelime
print(f"\nSon 20k kayitta benzersizlik:  %{yeni_oran*100:.1f}", flush=True)
print(f"Tahmini yeni kelime (eksiklerden): ~{tahmini_yeni_kelime:,.0f}", flush=True)
print(f"Tahmini son toplam kelime:     ~{tahmini_toplam_kelime:,.0f}", flush=True)
print(f"Kelime bazinda tamamlanma:     ~%{kelime/tahmini_toplam_kelime*100:.1f}", flush=True)

# --- 3) Prefix bazinda ---
print(f"\nPrefix bazinda tamamlanma:     %{toplam_prefix/(toplam_prefix+n_prefix)*100:.1f}", flush=True)

# --- 4) Genel agirlikli ortalama ---
genel = (kayit/tahmini_toplam_kayit)*100
print(f"\n>>> GENEL (kayit bazinda):     ~%{genel:.1f} tamam, %{100-genel:.1f} eksik", flush=True)

con.close()
