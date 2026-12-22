# -*- coding: utf-8 -*-
"""
Tirsik.net Ferheng (Kurtce Sozluk) Scraper
==========================================
Yavas ama guvenli strateji:
  - pair=herziman  -> tek istekte tum dil ciftleri
  - 500 sonuc limitini asan prefix'leri recursive 3-4 harfe boler
  - id bazinda benzersizlestirme (tekrar yok)
  - SQLite + checkpoint -> yarim kalirsa kaldigi yerden devam
  - Exponential backoff (429/503/timeout)
  - 2-3 sn jitter gecikme (insan gibi)

Kullanim (proje kokunden):
  python scraper/scraper.py            # baslat / devam et (resume otomatik)
  python scraper/scraper.py --status    # ilerleme ozeti
  python scraper/scraper.py --reset-progress  # sadece progress'i sifirla (kayitlari koru)
"""
import sqlite3, requests, json, time, random, sys, os, argparse
from datetime import datetime, timedelta

BASE = "https://tirsik.net/index.php"
DB_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ferheng.db"
)

LANGS = {0:"kurmanci",1:"zazaki",2:"sorani",3:"tirki",4:"ingilizi",
         5:"elmani",6:"rusi",7:"koreyi",8:"esperanto"}

# Alfabe: Standart 26 Latin ASCII harf (tirsik.net API tum aksanlari ASCII'ye normalize eder: e/e/e->e, s/s->s, c/c->c)
ALPHABET = list("abcdefghijklmnopqrstuvwxyz")

MAX_RESULTS = 500      # sunucu limiti
MAX_DEPTH = 8          # prefix maksimum harf sayisi
DELAY_MIN = 2.0        # istekler arasi min gecikme (sn)
DELAY_MAX = 3.0        # istekler arasi maks gecikme (sn)
BACKOFF_BASE = 5.0     # hata ilk bekleme (sn)
BACKOFF_MAX = 600.0    # hata bekleme ust siniri (10 dk)
TIMEOUT = 45           # istek timeout (sn)
PAIR = "herziman"      # tum dil ciftleri tek istekte
JINA = "https://r.jina.ai/"   # ban asma fallback proxy (Jina AI Reader)

def get_db():
    conn = sqlite3.connect(DB_PATH, timeout=60)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    conn.execute("PRAGMA busy_timeout=60000")
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS entries (
        id INTEGER PRIMARY KEY,
        word TEXT,
        content TEXT,
        url TEXT,
        from_lang INTEGER,
        to_lang INTEGER,
        pair_key TEXT,
        raw TEXT,
        scraped_at TEXT
    );
    CREATE TABLE IF NOT EXISTS progress (
        prefix TEXT PRIMARY KEY,
        pair TEXT,
        total_count INTEGER,
        returned INTEGER,
        done INTEGER DEFAULT 1,
        done_at TEXT
    );
    CREATE INDEX IF NOT EXISTS idx_entries_word ON entries(word);
    CREATE INDEX IF NOT EXISTS idx_entries_url ON entries(url);
    CREATE INDEX IF NOT EXISTS idx_entries_fromto ON entries(from_lang, to_lang);
    CREATE TABLE IF NOT EXISTS claim (
        prefix TEXT PRIMARY KEY,
        worker TEXT,
        at TEXT
    );
    CREATE TABLE IF NOT EXISTS failed_prefixes (
        prefix TEXT PRIMARY KEY,
        total_count INTEGER,
        returned INTEGER,
        reason TEXT,
        failed_at TEXT
    );
    """)
    conn.commit()
    return conn

def is_done(conn, prefix):
    cur = conn.execute("SELECT 1 FROM progress WHERE prefix=? AND done=1", (prefix,))
    return cur.fetchone() is not None

def mark_done(conn, prefix, tc, returned, done=None):
    # done verilmezse: eksik kalan (tc>returned) prefix'ler done=0 kalir -> sonraki turda tekrar denenir
    if done is None:
        done = 1 if tc == returned else 0
    for attempt in range(5):
        try:
            conn.execute(
                "INSERT OR REPLACE INTO progress(prefix,pair,total_count,returned,done,done_at) VALUES(?,?,?,?,?,?)",
                (prefix, PAIR, tc, returned, done, datetime.now().isoformat()))
            conn.commit()
            return
        except sqlite3.OperationalError as e:
            if "locked" in str(e) and attempt < 4:
                time.sleep(2 * (attempt + 1))
                continue
            raise

def save_results(conn, results, prefix):
    now = datetime.now().isoformat()
    rows = []
    for r in results:
        rid = r.get("id")
        if rid is None:
            continue
        rows.append((
            rid, r.get("word",""), r.get("content",""), r.get("url",""),
            r.get("from"), r.get("to"),
            f"{r.get('from')}-{r.get('to')}", json.dumps(r, ensure_ascii=False), now))
    for attempt in range(5):
        try:
            conn.executemany(
                "INSERT OR IGNORE INTO entries(id,word,content,url,from_lang,to_lang,pair_key,raw,scraped_at) "
                "VALUES(?,?,?,?,?,?,?,?,?)", rows)
            conn.commit()
            return len(rows)
        except sqlite3.OperationalError as e:
            if "locked" in str(e) and attempt < 4:
                time.sleep(2 * (attempt + 1))
                continue
            raise

class Scraper:
    def __init__(self, jina_mode="auto", jina_key=None):
        # jina_mode: "auto" (fallback, oncelik direkt), "only" (her zaman jina), "off" (kapali)
        self.jina_mode = jina_mode
        self.jina_key = jina_key
        self.session = requests.Session()
        self._set_headers(self.session)
        self.request_count = 0
        self.error_count = 0
        self.jina_count = 0
        self.jina_fail = 0

    def _set_headers(self, s):
        s.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                          "(KHTML, like Gecko) Chrome/120.0 Safari/537.36",
            "Accept": "application/json, text/plain, */*",
            "Accept-Language": "ku,tr,en;q=0.9",
            "Referer": BASE + "/ferheng",
            "Connection": "keep-alive",
        })

    def _jina_search(self, query):
        """Jina AI Reader uzerinden ferheng/search (ban asma fallback).
        Jina JSON'u kendi zarfina sarar -> data.content icinde string olarak gelir."""
        target = f"{BASE}/ferheng/search?query={query}&pair={PAIR}"
        h = {"Accept": "application/json"}
        if self.jina_key:
            h["Authorization"] = "Bearer " + self.jina_key
        try:
            r = requests.get(JINA + target, headers=h, timeout=60)
            if r.status_code in (429, 503):
                print(f"    [jina rate-limit {r.status_code}] {query}")
                self.jina_fail += 1
                return None
            r.raise_for_status()
            env = r.json()
            content_str = env.get("data", {}).get("content", "") or env.get("content", "")
            inner = json.loads(content_str)
            result = inner.get("result", {})
            results = result.get("results", {})
            tc = result.get("totalCount") or 0
            if isinstance(results, dict):
                flat = []
                for k, v in results.items():
                    flat.extend(v)
            else:
                flat = results if isinstance(results, list) else []
            return tc, len(flat), flat
        except Exception as e:
            self.jina_fail += 1
            print(f"    [jina hata] {query}: {type(e).__name__}: {e}")
            return None

    def search(self, query):
        # Sadece-Jina modu: direkt atla, her zaman Jina (ban asma guvenli mod)
        if self.jina_mode == "only":
            for attempt in range(4):
                res = self._jina_search(query)
                if res is not None:
                    self.jina_count += 1
                    return res
                time.sleep(min(BACKOFF_BASE * (2 ** attempt), BACKOFF_MAX))
            print(f"    !! {query} Jina 4 denemede basarisiz, ATLANDI")
            return None, 0, []

        params = {"query": query, "pair": PAIR}
        backoff = BACKOFF_BASE
        for attempt in range(8):
            try:
                r = self.session.get(BASE + "/ferheng/search", params=params, timeout=TIMEOUT)
                self.request_count += 1
                if r.status_code in (429, 502, 503, 504):
                    print(f"    [rate-limit/server-err {r.status_code}] {query} -> Jina fallback...")
                    self.error_count += 1
                    if self.jina_mode == "auto":
                        res = self._jina_search(query)
                        if res is not None:
                            self.jina_count += 1
                            print(f"    [jina OK] {query} ban asildi")
                            return res
                    time.sleep(backoff + random.uniform(0, 2))
                    backoff = min(backoff * 2, BACKOFF_MAX)
                    continue
                if r.status_code == 500:
                    print(f"    [500] {query} -> {backoff:.0f}sn bekleniyor...")
                    time.sleep(backoff)
                    backoff = min(backoff * 2, BACKOFF_MAX)
                    self.error_count += 1
                    continue
                r.raise_for_status()
                data = r.json()
                result = data.get("result", {})
                results = result.get("results", {})
                tc = result.get("totalCount") or 0
                if isinstance(results, dict):
                    flat = []
                    for k, v in results.items():
                        flat.extend(v)
                else:
                    flat = results if isinstance(results, list) else []
                return tc, len(flat), flat
            except (requests.ConnectionError, requests.Timeout) as e:
                self.error_count += 1
                print(f"    [baglanti hatasi] {query}: {type(e).__name__} -> Jina fallback...")
                if self.jina_mode == "auto":
                    res = self._jina_search(query)
                    if res is not None:
                        self.jina_count += 1
                        print(f"    [jina OK] {query} ban asildi")
                        return res
                print(f"    -> {backoff:.0f}sn bekleniyor (deneme {attempt+1}/8)")
                time.sleep(backoff + random.uniform(0, 3))
                backoff = min(backoff * 2, BACKOFF_MAX)
                self.session.close()
                self.session = requests.Session()
                self._set_headers(self.session)
            except Exception as e:
                self.error_count += 1
                print(f"    [beklenmeyen hata] {query}: {e} -> {backoff:.0f}sn")
                time.sleep(backoff)
                backoff = min(backoff * 2, BACKOFF_MAX)
        print(f"    !! {query} 8 denemede basarisiz, ATLANDI")
        return None, 0, []

def scrape_prefix(scraper, conn, prefix, depth, stats):
    """Prefix'i tara; tamamlandiysa True, eksik kaldiysa False dondurur.
    - tc<=MAX_RESULTS: prefix tamamdir (done=1)
    - tc>MAX_RESULTS: cocuklara bolunur; tum cocuklar tamamlanirsa prefix tamamdir (done=1)
    - bir cocuk eksik kalirsa (MAX_DEPTH asimi, istek hatasi) prefix done=0 kalir -> tekrar denenir
    """
    if is_done(conn, prefix):
        return True
    if len(prefix) > MAX_DEPTH:
        print(f"    !! MAX_DEPTH asildi: {prefix} -> atlandi")
        return False
    tc, returned, results = scraper.search(prefix)
    if tc is None:
        return False
    saved = save_results(conn, results, prefix) if results else 0
    stats["requests"] += 1
    stats["entries"] += saved
    stats["prefixes_done"] += 1
    elap = (datetime.now() - stats["start"]).total_seconds()
    rate = stats["requests"] / elap if elap > 0 else 0
    print(f"[{prefix:6}] tc={tc:6} got={returned:4} saved={saved:4} | "
          f"kayit={stats['entries']:6} istek={stats['requests']:5} "
          f"({rate:.2f}/sn) hata={scraper.error_count} jina={scraper.jina_count}")
    complete = tc <= MAX_RESULTS
    if tc > MAX_RESULTS and len(prefix) < MAX_DEPTH:
        complete = True
        for ch in ALPHABET:
            if not scrape_prefix(scraper, conn, prefix + ch, depth + 1, stats):
                complete = False
    if tc > MAX_RESULTS and len(prefix) >= MAX_DEPTH:
        # Derinlik siniri: bolunemiyor -> done=0 birak, failed_prefixes tablosuna kaydet
        complete = False
        now = datetime.now().isoformat()
        try:
            conn.execute(
                "INSERT OR REPLACE INTO failed_prefixes(prefix,total_count,returned,reason,failed_at) VALUES(?,?,?,?,?)",
                (prefix, tc, returned, "MAX_DEPTH reached", now))
            conn.commit()
        except Exception:
            pass
        print(f"    !! MAX_DEPTH sinirinda eksik kaldi: {prefix} tc={tc} (eksik {tc-returned} kayit)")
    if complete:
        mark_done(conn, prefix, tc, returned, done=1)
    else:
        mark_done(conn, prefix, tc, returned)  # done=0 -> sonraki turda tekrar denenir
    time.sleep(random.uniform(DELAY_MIN, DELAY_MAX))
    return complete

CLAIM_STALE = timedelta(minutes=30)

def load_pending_seeds(conn, first_letters):
    """Done olmayan seed prefix'leri dondurur (random sirali).
    - 2 harflik done=0 seed'ler (yeni isler)
    - done=0 kalmis tum prefix'ler (her uzunluk)
    done=1 olanlar ise disarida kalir."""
    done = set(r[0] for r in conn.execute("SELECT prefix FROM progress WHERE done=1"))
    pending = [a + b for a in first_letters for b in ALPHABET if (a + b) not in done]
    pending = list(set(pending) | set(r[0] for r in conn.execute("SELECT prefix FROM progress WHERE done=0")))
    random.shuffle(pending)
    return pending

def claim_next(conn, pool, worker_id):
    """Havuzdan bir seed prefix'i atomik sekilde sahiplenir.
    Baska worker sahiplendiysse atlanir. 30dk'dan eski claim'ler
    temizlenip tekrar sahiplenilebilir."""
    cutoff = (datetime.now() - CLAIM_STALE).isoformat()
    for attempt in range(5):
        try:
            conn.execute("DELETE FROM claim WHERE at < ?", (cutoff,))
            conn.commit()
            break
        except sqlite3.OperationalError:
            time.sleep(1)

    while pool:
        p = pool.pop()
        if is_done(conn, p):
            continue
        for attempt in range(5):
            try:
                cur = conn.execute(
                    "INSERT INTO claim(prefix,worker,at) VALUES(?,?,?)",
                    (p, worker_id, datetime.now().isoformat()))
                conn.commit()
                if cur.rowcount and cur.rowcount > 0:
                    return p
                break
            except sqlite3.IntegrityError:
                break
            except sqlite3.OperationalError:
                time.sleep(1)
    return None

def show_status(conn):
    e = conn.execute("SELECT COUNT(*) FROM entries").fetchone()[0]
    p = conn.execute("SELECT COUNT(*) FROM progress WHERE done=1").fetchone()[0]
    w = conn.execute("SELECT COUNT(DISTINCT word) FROM entries").fetchone()[0]
    u = conn.execute("SELECT COUNT(DISTINCT url) FROM entries").fetchone()[0]
    print(f"\n=== DURUM ===")
    print(f"Toplam kayit (id):      {e}")
    print(f"Benzersiz kelime:       {w}")
    print(f"Benzersiz slug (url):   {u}")
    print(f"Taranmis prefix:        {p}")
    print(f"\nDil cifti bazinda:")
    for row in conn.execute(
        "SELECT pair_key, COUNT(*) FROM entries GROUP BY pair_key ORDER BY COUNT(*) DESC"):
        pkey = row[0]
        parts = pkey.split("-")
        a, b = (parts + ["",""])[:2]
        na = LANGS.get(int(a)) if a.isdigit() else a
        nb = LANGS.get(int(b)) if b.isdigit() else b
        print(f"  {na:10} -> {nb:10}: {row[1]}")
    conn.close()

def main():
    if hasattr(sys.stdout, 'reconfigure'):
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except Exception:
            pass
    ap = argparse.ArgumentParser(description="Tirsik Ferheng Scraper")
    ap.add_argument("--status", action="store_true", help="ilerleme ozeti")
    ap.add_argument("--reset-progress", action="store_true", help="progress'i sifirla (kayitlari koru)")
    ap.add_argument("--start-prefix", default="", help="bu prefix'ten basla")
    ap.add_argument("--letters", default="", help="sadece bu baslangic harfleriyle tara (orn: 'abcde') - paralel calistirma icin")
    ap.add_argument("--worker-id", default="", help="worker kimlik etiketi (log icin)")
    ap.add_argument("--claim", action="store_true",
                    help="dinamik is-kuyrugu modu: seed prefix'leri paylasilmis kuyruktan al (paralel icin)")
    ap.add_argument("--jina", action="store_true", help="tum istekleri Jina uzerinden yap (ban asma, yavas)")
    ap.add_argument("--jina-key", default=os.environ.get("JINA_API_KEY",""), help="Jina API anahtari (rate limit icin, veya JINA_API_KEY env)")
    args = ap.parse_args()

    conn = get_db()
    if args.status:
        show_status(conn)
        return
    if args.reset_progress:
        conn.execute("DELETE FROM progress")
        conn.commit()
        print("progress sifirlandi (entries korundu)")
        conn.close()
        return

    jina_mode = "only" if args.jina else "auto"
    jina_key = args.jina_key or None
    scraper = Scraper(jina_mode=jina_mode, jina_key=jina_key)
    stats = {"requests":0, "entries":0, "prefixes_done":0, "claimed":0,
             "start":datetime.now(), "errors":0}
    worker_tag = f"[Worker {args.worker_id}] " if args.worker_id else ""
    first_letters = list(args.letters) if args.letters else ALPHABET
    print(f"{worker_tag}Tirsik Ferheng Scraper basliyor...")
    print(f"{worker_tag}Taranacak harfler ({len(first_letters)}): {''.join(first_letters)}")
    print(f"{worker_tag}Pair: {PAIR} | MaxResults: {MAX_RESULTS} | MaxDepth: {MAX_DEPTH}")
    print(f"Jina fallback: {jina_mode}" + (" (API key: evet)" if jina_key else " (anahtarsiz - dusuk rate limit)"))
    print(f"Gecikme: {DELAY_MIN}-{DELAY_MAX}sn | DB: {DB_PATH}")
    print(f"Baslangic: {stats['start'].strftime('%Y-%m-%d %H:%M:%S')}")
    print("-"*70)

    try:
        if args.claim:
            print(f"{worker_tag}Dinamik is kuyrugu modu: seed prefix'ler paylasilmis kuyruktan alinacak")
            pool = load_pending_seeds(conn, first_letters)
            print(f"{worker_tag}Bekleyen seed prefix: {len(pool)}")
            while True:
                while pool:
                    p = claim_next(conn, pool, args.worker_id or "worker")
                    if p is None:
                        continue
                    stats["claimed"] += 1
                    print(f"{worker_tag}SAHIPLENDI: [{p}] (kalan havuz: {len(pool)})")
                    scrape_prefix(scraper, conn, p, 2, stats)
                    conn.execute("DELETE FROM claim WHERE prefix=?", (p,))
                    conn.commit()
                time.sleep(2)
                pool = load_pending_seeds(conn, first_letters)
                if not pool:
                    break
            print(f"{worker_tag}Kuyruk bosaldi, tum seed prefix'ler tamamlandi.")
        elif args.start_prefix:
            scrape_prefix(scraper, conn, args.start_prefix, len(args.start_prefix), stats)
        else:
            for a in first_letters:
                for b in ALPHABET:
                    scrape_prefix(scraper, conn, a + b, 2, stats)
    except KeyboardInterrupt:
        print("\n\n!! Kullanici durdurdu. Kaydedilen veri korundu.")
        print("Devam icin ayni komutu tekrar calistir (resume otomatik).")
    finally:
        elap = datetime.now() - stats["start"]
        print("-"*70)
        print(f"Bitti. Gecen sure: {elap}")
        print(f"Jina: {getattr(scraper,'jina_count',0)} basarili, "
              f"{getattr(scraper,'jina_fail',0)} basarisiz fallback")
        conn2 = get_db()
        show_status(conn2)

if __name__ == "__main__":
    main()
