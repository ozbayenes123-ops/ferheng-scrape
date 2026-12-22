# -*- coding: utf-8 -*-
"""
Paralel Ferheng Scraper Launcher (dinamik is kuyrugu)
=====================================================
Eski statik alfabe bolumu yerine: tum workerlar ayni SQLite is kuyruguna
baglanir, done olmayan seed prefix'leri atomik sekilde sahiplenir.
Biten worker hic beklemez - kuyruktan bir sonraki isi kapan.

- Dengeli is bolumu: agir harf yuklulugu tek worker'a binmez
- Coken worker'in claim'i 30dk sonra digerleri tarafindan devralinir
- Resume otomatik (progress + claim tablosu)

Kullanim (proje kokunden):
  python scraper/parallel_run.py            # 3 worker (varsayilan)
  python scraper/parallel_run.py -w 5       # 5 worker
  python scraper/parallel_run.py --status   # genel durum ozeti
"""
import subprocess, sys, os, time, signal, argparse
from datetime import datetime

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
SCRAPER = os.path.join(SCRIPT_DIR, "scraper.py")

def main():
    ap = argparse.ArgumentParser(description="Paralel Ferheng Scraper Launcher (dinamik is kuyrugu)")
    ap.add_argument("-w", "--workers", type=int, default=3,
                    help="worker sayisi (varsayilan: 3)")
    ap.add_argument("--status", action="store_true",
                    help="genel durum ozeti goster")
    ap.add_argument("--jina", action="store_true",
                    help="tum istekleri Jina uzerinden yap")
    ap.add_argument("--jina-key", default="",
                    help="Jina API anahtari")
    args = ap.parse_args()

    # --status: direkt scraper'a yonlendir
    if args.status:
        subprocess.run([sys.executable, SCRAPER, "--status"], cwd=SCRIPT_DIR)
        return

    n = args.workers
    start = datetime.now()

    print("=" * 70)
    print(f"  PARALEL FERHENG SCRAPER - {n} Worker (dinamik is kuyrugu)")
    print(f"  Baslangic: {start.strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)
    print("  Workerlar paylasilmis kuyruktan seed prefix sahiplenir.")
    print("  Is bolumu dinamik: biten worker hic beklemez, yeni is kapar.")
    print("=" * 70)
    print()

    # Worker processleri baslat (hepsi --claim modunda, harf sablonu yok)
    procs = []
    log_files = []
    for i in range(1, n + 1):
        log_path = os.path.join(SCRIPT_DIR, f"worker_{i}.log")
        log_f = open(log_path, "w", encoding="utf-8", buffering=1)  # line-buffered

        cmd = [sys.executable, "-u", SCRAPER,
               "--claim", "--worker-id", str(i)]
        if args.jina:
            cmd.append("--jina")
        if args.jina_key:
            cmd.extend(["--jina-key", args.jina_key])

        p = subprocess.Popen(cmd, stdout=log_f, stderr=subprocess.STDOUT,
                             cwd=SCRIPT_DIR)
        procs.append((p, i))
        log_files.append(log_f)
        print(f"  [+] Worker {i} baslatildi (PID: {p.pid}) -> worker_{i}.log")

    print(f"\n  Tum workerlar calisiyor. Durdurmak icin Ctrl+C")
    print(f"  Log dosyalari: worker_1.log ... worker_{n}.log")
    print(f"  Durum icin: python parallel_run.py --status")
    print()

    # Ctrl+C ile tum workerlari durdur
    def signal_handler(sig, frame):
        print("\n\n!! Kullanici durdurdu. Workerlar kapatiliyor...")
        for p, _ in procs:
            if p.poll() is None:
                p.terminate()
        for p, _ in procs:
            try:
                p.wait(timeout=5)
            except Exception:
                p.kill()
        for lf in log_files:
            try:
                lf.close()
            except Exception:
                pass
        # Claim temizligi
        try:
            import sqlite3
            db_path = os.path.join(PROJECT_ROOT, "ferheng.db")
            conn = sqlite3.connect(db_path, timeout=10)
            conn.execute("DELETE FROM claim")
            conn.commit()
            conn.close()
        except Exception:
            pass
        elapsed = datetime.now() - start
        print(f"Tum workerlar durduruldu. Gecen sure: {elapsed}")
        print("Devam icin ayni komutu tekrar calistir (resume otomatik).")
        # Durum ozeti goster
        subprocess.run([sys.executable, SCRAPER, "--status"], cwd=SCRIPT_DIR)
        sys.exit(0)

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    # Workerlar bitene kadar bekle, periyodik durum goster
    check_interval = 60  # her 60 saniyede durum guncelle
    last_check = time.time()

    while True:
        all_done = True
        for p, _ in procs:
            if p.poll() is None:
                all_done = False
        if all_done:
            break

        # Periyodik durum ciktisi
        if time.time() - last_check >= check_interval:
            last_check = time.time()
            elapsed = datetime.now() - start
            alive = sum(1 for p, _ in procs if p.poll() is None)
            done = n - alive
            print(f"  [{elapsed}] Calisan: {alive}/{n} worker | "
                  f"Biten: {done}")
            # Her worker'in son satirini goster
            for i in range(1, n + 1):
                log_path = os.path.join(SCRIPT_DIR, f"worker_{i}.log")
                try:
                    with open(log_path, "r", encoding="utf-8") as f:
                        lines = f.readlines()
                        if lines:
                            last = lines[-1].strip()
                            if last:
                                print(f"    W{i}: {last}")
                except Exception:
                    pass
            print()

        time.sleep(5)

    # Temizlik
    for lf in log_files:
        lf.close()

    elapsed = datetime.now() - start
    print("=" * 70)
    print(f"  TAMAMLANDI! Gecen sure: {elapsed}")
    print("=" * 70)
    for p, wid in procs:
        rc = p.returncode
        status = "OK" if rc == 0 else f"HATA (kod: {rc})"
        print(f"  Worker {wid}: {status}")
    print()

    # Final durum
    subprocess.run([sys.executable, SCRAPER, "--status"], cwd=SCRIPT_DIR)

if __name__ == "__main__":
    main()
