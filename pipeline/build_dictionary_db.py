#!/usr/bin/env python3
"""Build the SQLite database consumed by the Android dictionary app.

The builder deliberately keeps the two upstream sources separate. A word is
not a stable identity across sources: Wiktionary can repeat it by part of
speech, while Tirsik stores one row per language-direction entry.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import sqlite3
import sys
import unicodedata
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, Iterator
from urllib.parse import quote

try:
    import requests
except ImportError as exc:  # pragma: no cover - exercised by installation
    raise SystemExit("Install pipeline dependencies first: pip install -r requirements.txt") from exc


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUT = PROJECT_ROOT / "artifacts" / "dictionary.db"
DEFAULT_MANIFEST = PROJECT_ROOT / "artifacts" / "dictionary_manifest.json"
DEFAULT_CACHE = PROJECT_ROOT / "sources"
DEFAULT_TIRSIK_DB = PROJECT_ROOT / "ferheng.db"

GITHUB_REPO = "Kurdish-Tech/kurdish-tech.github.io"
GITHUB_REF = "81cf23f06109dc5521d570a2b33e746435b77484"
GITHUB_RAW = "https://raw.githubusercontent.com/{repo}/{ref}/public/data/{lang}/{path}"

WIKTIONARY_LANGUAGES = {
    "ku": "Kurmanci",
    "sor": "Sorani",
    "zza": "Zazaki",
}

TIRSIK_LANGUAGES = {
    0: "ku",
    1: "zza",
    2: "sor",
    3: "tr",
    4: "en",
    5: "de",
    6: "ru",
    7: "ko",
    8: "eo",
}

FOLD_TRANSLATION = str.maketrans(
    {
        "ı": "i",
        "İ": "i",
        "ß": "ss",
        "ٱ": "ا",
        "أ": "ا",
        "إ": "ا",
        "آ": "ا",
        "ى": "ي",
        "ة": "ه",
        "ی": "ي",
        "ک": "ك",
    }
)


def normalize_search(value: str) -> str:
    """Create a tolerant search key without changing the displayed value."""

    decomposed = unicodedata.normalize("NFKD", value or "").casefold()
    decomposed = decomposed.translate(FOLD_TRANSLATION)
    plain = "".join(char for char in decomposed if not unicodedata.combining(char))
    return re.sub(r"\s+", " ", plain).strip()


def html_to_text(value: str) -> str:
    """Turn Tirsik's small HTML fragments into safe display text."""

    text = html.unescape(value or "")
    text = text.replace("\r\n", "\n").replace("\r", "\n").replace("\u00a0", " ")
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.IGNORECASE)
    text = re.sub(r"</(?:p|div|li|h[1-6])\s*>", "\n", text, flags=re.IGNORECASE)
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n[ \t]+", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _download_json(
    session: requests.Session,
    url: str,
    cache_path: Path,
    timeout: int = 90,
) -> object:
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    if cache_path.exists():
        raw = cache_path.read_bytes()
    else:
        response = session.get(url, timeout=timeout)
        response.raise_for_status()
        raw = response.content
        cache_path.write_bytes(raw)
    return json.loads(raw.decode("utf-8"))


def iter_github_records(
    session: requests.Session,
    ref: str,
    cache_dir: Path,
    max_files: int | None = None,
) -> Iterator[dict]:
    """Yield one normalized release row per Wiktionary gloss."""

    downloaded_files = 0
    for lang_code in WIKTIONARY_LANGUAGES:
        index_url = GITHUB_RAW.format(repo=GITHUB_REPO, ref=ref, lang=lang_code, path="index.json")
        index_path = cache_dir / "kurdish-tech" / ref / lang_code / "index.json"
        index = _download_json(session, index_url, index_path)
        if not isinstance(index, dict) or not isinstance(index.get("letters"), dict):
            raise ValueError(f"Invalid dictionary index for {lang_code}")

        for parts in index["letters"].values():
            for part in parts:
                if max_files is not None and downloaded_files >= max_files:
                    return
                filename = part["file"]
                url_path = quote(filename, safe="/")
                url = GITHUB_RAW.format(repo=GITHUB_REPO, ref=ref, lang=lang_code, path=url_path)
                cache_path = cache_dir / "kurdish-tech" / ref / lang_code / filename
                payload = _download_json(session, url, cache_path)
                downloaded_files += 1
                if not isinstance(payload, list):
                    raise ValueError(f"Invalid dictionary chunk: {lang_code}/{filename}")

                for ordinal, item in enumerate(payload):
                    if not isinstance(item, dict):
                        continue
                    word = str(item.get("word") or "").strip()
                    if not word:
                        continue
                    glosses = item.get("glosses") or [""]
                    if not isinstance(glosses, list):
                        glosses = [str(glosses)]
                    for gloss_ordinal, gloss in enumerate(glosses):
                        definition = str(gloss or "").strip()
                        yield {
                            "source": "kurdish-tech",
                            "source_ref": f"{lang_code}/{filename}#{ordinal}",
                            "word": word,
                            "word_folded": normalize_search(word),
                            "language_code": lang_code,
                            "from_language_code": None,
                            "to_language_code": None,
                            "pos": str(item.get("pos") or "").strip(),
                            "pos_title": str(item.get("pos_title") or "").strip(),
                            "definition_ordinal": gloss_ordinal,
                            "definition": definition,
                        }


def iter_tirsik_records(db_path: Path) -> Iterator[dict]:
    """Yield rows from the locally collected Tirsik database."""

    if not db_path.exists():
        raise FileNotFoundError(f"Tirsik database not found: {db_path}")

    source = sqlite3.connect(str(db_path))
    source.row_factory = sqlite3.Row
    try:
        query = """
            SELECT id, word, content, url, from_lang, to_lang
            FROM entries
            ORDER BY id
        """
        for row in source.execute(query):
            word = str(row["word"] or "").strip()
            if not word:
                continue
            from_code = TIRSIK_LANGUAGES.get(row["from_lang"])
            to_code = TIRSIK_LANGUAGES.get(row["to_lang"])
            url = str(row["url"] or "").strip()
            yield {
                "source": "tirsik",
                "source_ref": url or str(row["id"]),
                "word": word,
                "word_folded": normalize_search(word),
                "language_code": from_code,
                "from_language_code": from_code,
                "to_language_code": to_code,
                "pos": "",
                "pos_title": "",
                "definition_ordinal": 0,
                "definition": html_to_text(str(row["content"] or "")),
            }
    finally:
        source.close()


def initialize_database(connection: sqlite3.Connection) -> None:
    connection.executescript(
        """
        PRAGMA foreign_keys = ON;
        PRAGMA user_version = 2;

        CREATE TABLE metadata (
            key TEXT PRIMARY KEY NOT NULL,
            value TEXT NOT NULL
        );

        CREATE TABLE sources (
            code TEXT PRIMARY KEY NOT NULL,
            name TEXT NOT NULL,
            version TEXT NOT NULL,
            license TEXT NOT NULL,
            attribution TEXT NOT NULL
        );

        CREATE TABLE entries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source TEXT NOT NULL REFERENCES sources(code),
            source_ref TEXT NOT NULL,
            word TEXT NOT NULL,
            word_folded TEXT NOT NULL,
            language_code TEXT,
            from_language_code TEXT,
            to_language_code TEXT,
            pos TEXT NOT NULL DEFAULT '',
            pos_title TEXT NOT NULL DEFAULT '',
            definition_ordinal INTEGER NOT NULL DEFAULT 0,
            definition TEXT NOT NULL DEFAULT '',
            UNIQUE(source, source_ref, definition_ordinal)
        );

        CREATE INDEX entries_word_folded_idx ON entries(word_folded);
        CREATE INDEX entries_source_idx ON entries(source);
        CREATE INDEX entries_language_idx ON entries(language_code, from_language_code, to_language_code);
        """
    )
    connection.executemany(
        "INSERT INTO sources(code, name, version, license, attribution) VALUES (?, ?, ?, ?, ?)",
        [
            (
                "kurdish-tech",
                "Kurdish-Tech / Wîkîferheng",
                "pinned Git commit",
                "CC BY-SA 4.0 + GFDL",
                "Kurdish-Tech/kurdish-tech.github.io; Wîkîferheng/Wiktionary contributors",
            ),
            (
                "tirsik",
                "Tirsik Ferheng",
                "local SQLite snapshot",
                "Redistribution status must be verified before public release",
                "tirsik.net",
            ),
        ],
    )


def insert_records(connection: sqlite3.Connection, records: Iterable[dict], batch_size: int = 1000) -> Counter:
    counts: Counter = Counter()
    batch: list[tuple] = []
    for record in records:
        batch.append(
            (
                record["source"],
                record["source_ref"],
                record["word"],
                record["word_folded"],
                record["language_code"],
                record["from_language_code"],
                record["to_language_code"],
                record["pos"],
                record["pos_title"],
                record["definition_ordinal"],
                record["definition"],
            )
        )
        counts[record["source"]] += 1
        if len(batch) >= batch_size:
            connection.executemany(
                """
                INSERT OR IGNORE INTO entries(
                    source, source_ref, word, word_folded,
                    language_code, from_language_code, to_language_code,
                    pos, pos_title, definition_ordinal, definition
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                batch,
            )
            batch.clear()
    if batch:
        connection.executemany(
            """
            INSERT OR IGNORE INTO entries(
                source, source_ref, word, word_folded,
                language_code, from_language_code, to_language_code,
                pos, pos_title, definition_ordinal, definition
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            batch,
        )
    return counts


def build_fts(connection: sqlite3.Connection) -> None:
    try:
        connection.execute(
            """
            CREATE VIRTUAL TABLE entries_fts USING fts4(
                word_folded,
                content='entries'
            )
            """
        )
    except sqlite3.OperationalError as exc:
        raise RuntimeError("This Python SQLite build does not provide FTS4") from exc
    connection.execute(
        "INSERT INTO entries_fts(rowid, word_folded) SELECT id, word_folded FROM entries"
    )


def write_metadata(connection: sqlite3.Connection, github_ref: str, counts: Counter) -> dict:
    total = connection.execute("SELECT COUNT(*) FROM entries").fetchone()[0]
    distinct_words = connection.execute("SELECT COUNT(DISTINCT word) FROM entries").fetchone()[0]
    source_counts = {
        source: connection.execute("SELECT COUNT(*) FROM entries WHERE source = ?", (source,)).fetchone()[0]
        for source in ("kurdish-tech", "tirsik")
    }
    source_distinct_words = {
        source: connection.execute("SELECT COUNT(DISTINCT word) FROM entries WHERE source = ?", (source,)).fetchone()[0]
        for source in ("kurdish-tech", "tirsik")
    }
    directions = [
        {"from": from_code, "to": to_code}
        for from_code, to_code in connection.execute(
            """
            SELECT DISTINCT from_language_code, to_language_code
            FROM entries
            WHERE from_language_code IS NOT NULL AND to_language_code IS NOT NULL
            ORDER BY from_language_code, to_language_code
            """
        )
    ]
    metadata = {
        "schema_version": 2,
        "search_index": "fts4(word_folded)",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "github_repo": GITHUB_REPO,
        "github_ref": github_ref,
        "total_entries": total,
        "distinct_words": distinct_words,
        "source_counts": source_counts,
        "source_distinct_words": source_distinct_words,
        "pipeline_input_counts": dict(counts),
        "directions": directions,
    }
    for key, value in metadata.items():
        connection.execute("INSERT OR REPLACE INTO metadata(key, value) VALUES (?, ?)", (key, json.dumps(value, ensure_ascii=False)))
    return metadata


def build_database(args: argparse.Namespace) -> dict:
    output = Path(args.out).resolve()
    manifest_path = Path(args.manifest).resolve()
    cache_dir = Path(args.cache_dir).resolve()
    tirsik_db = Path(args.tirsik_db).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)

    if output.exists() and not args.force:
        raise FileExistsError(f"Output exists; pass --force to replace it: {output}")
    if output.exists():
        output.unlink()

    session = requests.Session()
    session.headers.update({"User-Agent": "FerhengDataBuilder/1.0", "Accept": "application/json"})
    connection = sqlite3.connect(str(output))
    try:
        initialize_database(connection)
        counts: Counter = Counter()
        if not args.skip_github:
            github_counts = insert_records(
                connection,
                iter_github_records(session, args.github_ref, cache_dir, args.max_github_files),
            )
            counts.update(github_counts)
            connection.commit()
        if not args.skip_tirsik:
            tirsik_counts = insert_records(connection, iter_tirsik_records(tirsik_db))
            counts.update(tirsik_counts)
            connection.commit()
        build_fts(connection)
        metadata = write_metadata(connection, args.github_ref, counts)
        connection.commit()
        connection.execute("VACUUM")
        integrity = connection.execute("PRAGMA integrity_check").fetchone()[0]
        if integrity != "ok":
            raise RuntimeError(f"SQLite integrity check failed: {integrity}")
    finally:
        connection.close()

    output_hash = sha256_bytes(output.read_bytes())
    manifest = {
        **metadata,
        "database": str(output),
        "database_bytes": output.stat().st_size,
        "database_sha256": output_hash,
        "tirsik_license_warning": not args.skip_tirsik,
    }
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default=str(DEFAULT_OUT), help="output SQLite path")
    parser.add_argument("--manifest", default=str(DEFAULT_MANIFEST), help="output build manifest path")
    parser.add_argument("--cache-dir", default=str(DEFAULT_CACHE), help="download cache directory")
    parser.add_argument("--tirsik-db", default=str(DEFAULT_TIRSIK_DB), help="local Tirsik SQLite path")
    parser.add_argument("--github-ref", default=GITHUB_REF, help="pinned Kurdish-Tech commit SHA or ref")
    parser.add_argument("--skip-github", action="store_true", help="do not download/import Kurdish-Tech data")
    parser.add_argument("--skip-tirsik", action="store_true", help="do not import local Tirsik data")
    parser.add_argument("--max-github-files", type=int, default=None, help="limit downloaded chunks for smoke tests")
    parser.add_argument("--force", action="store_true", help="replace an existing output database")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        manifest = build_database(args)
    except (FileExistsError, FileNotFoundError, RuntimeError, ValueError, requests.RequestException) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(manifest, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
