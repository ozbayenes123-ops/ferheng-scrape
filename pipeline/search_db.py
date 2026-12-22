#!/usr/bin/env python3
"""Search a generated dictionary database with the same contract as the app.

The Android client builds the same FTS query and ranking clause; this module
lets you verify search behaviour from the terminal and in pipeline tests.
"""

from __future__ import annotations

import argparse
import re
import sqlite3
import sys
from pathlib import Path

try:
    from .build_dictionary_db import DEFAULT_OUT, normalize_search
except ImportError:  # pragma: no cover - direct script execution
    from build_dictionary_db import DEFAULT_OUT, normalize_search

FTS_UNSAFE = re.compile(r"[^\w]", re.UNICODE)

RESULT_COLUMNS = (
    "e.id, e.source, e.word, e.definition, e.language_code, "
    "e.from_language_code, e.to_language_code, e.pos_title, e.source_ref"
)


def build_match(query: str) -> tuple[str, str]:
    """Return the FTS MATCH expression and the folded query string."""

    folded = normalize_search(query)
    terms = [FTS_UNSAFE.sub("", term) for term in folded.split(" ")]
    terms = [term for term in terms if term]
    return " ".join(f"{term}*" for term in terms), folded


def build_query(
    source: str | None = None,
    from_language_code: str | None = None,
    to_language_code: str | None = None,
) -> tuple[str, list[str]]:
    """Return SQL and placeholder predicates in argument order.

    The FTS table is the outer loop (CROSS JOIN keeps join order fixed); without
    it SQLite can scan the whole entries table for filtered queries.
    """

    where = ["entries_fts MATCH ?"]
    predicates: list[str] = []
    if source is not None:
        where.append("e.source = ?")
        predicates.append(source)
    if from_language_code is not None:
        where.append("e.from_language_code = ?")
        predicates.append(from_language_code)
    if to_language_code is not None:
        where.append("e.to_language_code = ?")
        predicates.append(to_language_code)

    sql = f"""
        SELECT {RESULT_COLUMNS}
        FROM entries_fts
        CROSS JOIN entries e ON e.id = entries_fts.rowid
        WHERE {' AND '.join(where)}
        ORDER BY CASE
            WHEN e.word_folded = ? THEN 0
            WHEN e.word_folded LIKE ? THEN 1
            ELSE 2
        END, e.word COLLATE NOCASE
        LIMIT ? OFFSET ?
    """
    return sql, predicates


def search(
    connection: sqlite3.Connection,
    query: str,
    source: str | None = None,
    from_language_code: str | None = None,
    to_language_code: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> list[dict]:
    match, folded = build_match(query)
    if not match:
        return []

    sql, predicates = build_query(source, from_language_code, to_language_code)
    args: list[object] = [match, *predicates, folded, f"{folded}%", limit, offset]
    previous_factory = connection.row_factory
    connection.row_factory = sqlite3.Row
    try:
        return [dict(row) for row in connection.execute(sql, args)]
    finally:
        connection.row_factory = previous_factory


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query")
    parser.add_argument("--db", default=str(DEFAULT_OUT))
    parser.add_argument("--source", choices=["kurdish-tech", "tirsik"])
    parser.add_argument("--from-code")
    parser.add_argument("--to-code")
    parser.add_argument("--limit", type=int, default=20)
    parser.add_argument("--offset", type=int, default=0)
    args = parser.parse_args(argv)

    db_path = Path(args.db)
    if not db_path.is_file():
        print(f"Database not found: {db_path}", file=sys.stderr)
        return 1
    connection = sqlite3.connect(str(db_path))
    try:
        rows = search(
            connection,
            args.query,
            source=args.source,
            from_language_code=args.from_code,
            to_language_code=args.to_code,
            limit=args.limit,
            offset=args.offset,
        )
    finally:
        connection.close()

    for row in rows:
        direction = ""
        if row["from_language_code"] or row["to_language_code"]:
            direction = f' [{row["from_language_code"]} → {row["to_language_code"]}]'
        definition = " ".join((row["definition"] or "").split())
        print(f'{row["word"]} ({row["source"]}){direction}: {definition[:140]}')
    print(f"{len(rows)} result(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
