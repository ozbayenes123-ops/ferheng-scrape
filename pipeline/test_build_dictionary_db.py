import hashlib
import json
import sqlite3
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path

from build_dictionary_db import (
    build_database,
    build_fts,
    html_to_text,
    initialize_database,
    insert_records,
    normalize_search,
)
from search_db import build_match, build_query, search


def make_record(**overrides):
    record = {
        "source": "kurdish-tech",
        "source_ref": "ku/a-1.json#0",
        "word": "şev",
        "word_folded": "sev",
        "language_code": "ku",
        "from_language_code": None,
        "to_language_code": None,
        "pos": "noun",
        "pos_title": "Nav",
        "definition_ordinal": 0,
        "definition": "gece",
    }
    record.update(overrides)
    return record


def build_memory_db(records):
    connection = sqlite3.connect(":memory:")
    initialize_database(connection)
    insert_records(connection, records)
    build_fts(connection)
    return connection


class DictionaryBuilderTests(unittest.TestCase):
    def test_search_normalization_preserves_display_separately(self):
        self.assertEqual(normalize_search("Şev û Roj"), "sev u roj")
        self.assertEqual(normalize_search("  كوردی  "), "كوردي")
        self.assertEqual(normalize_search("İstanbul"), "istanbul")
        self.assertEqual(normalize_search("  Çê   û  "), "ce u")

    def test_html_to_text_removes_markup_and_keeps_breaks(self):
        self.assertEqual(html_to_text("<i>roj</i><br />av &amp; ber"), "roj\nav & ber")

    def test_html_to_text_cleans_nbsp_and_extra_blank_lines(self):
        self.assertEqual(html_to_text("a&nbsp;b\n\n\n\nc"), "a b\n\nc")
        self.assertEqual(html_to_text("<p>a</p><p>b</p>"), "a\nb")

    def test_schema_and_fts_accept_both_sources(self):
        connection = build_memory_db(
            [
                make_record(definition="şev"),
                make_record(
                    source="tirsik",
                    source_ref="slug-1",
                    from_language_code="ku",
                    to_language_code="tr",
                    pos="",
                    pos_title="",
                    definition="gece",
                ),
            ]
        )
        count = connection.execute(
            "SELECT COUNT(*) FROM entries_fts WHERE entries_fts MATCH 'sev*'"
        ).fetchone()[0]
        self.assertEqual(count, 2)
        self.assertEqual(connection.execute("SELECT COUNT(*) FROM entries").fetchone()[0], 2)
        connection.close()

    def test_fts_indexes_only_folded_word_not_definition(self):
        connection = build_memory_db([make_record(definition="gece")])
        word_matches = connection.execute(
            "SELECT COUNT(*) FROM entries_fts WHERE entries_fts MATCH 'sev*'"
        ).fetchone()[0]
        definition_matches = connection.execute(
            "SELECT COUNT(*) FROM entries_fts WHERE entries_fts MATCH 'gece*'"
        ).fetchone()[0]
        self.assertEqual(word_matches, 1)
        self.assertEqual(definition_matches, 0)
        connection.close()

    def test_search_ranks_exact_then_prefix_and_tolerates_diacritics(self):
        connection = build_memory_db(
            [
                make_record(source_ref="ref#0", word="şeva", word_folded="seva", definition="bu gece"),
                make_record(source_ref="ref#1", word="şev", word_folded="sev", definition="gece"),
                make_record(source_ref="ref#2", word="şevik", word_folded="sevik", definition="gece gibi"),
            ]
        )
        rows = search(connection, "şêv")
        self.assertEqual([row["word"] for row in rows], ["şev", "şeva", "şevik"])
        connection.close()

    def test_search_filters_source_and_direction(self):
        connection = build_memory_db(
            [
                make_record(source_ref="ref#0", word="roj", word_folded="roj", definition="gün"),
                make_record(
                    source="tirsik",
                    source_ref="slug-1",
                    word="roj",
                    word_folded="roj",
                    from_language_code="ku",
                    to_language_code="tr",
                    pos="",
                    pos_title="",
                    definition="gündüz",
                ),
            ]
        )
        all_rows = search(connection, "roj")
        self.assertEqual(len(all_rows), 2)

        tirsik_rows = search(connection, "roj", source="tirsik")
        self.assertEqual(len(tirsik_rows), 1)
        self.assertEqual(tirsik_rows[0]["source"], "tirsik")

        directed = search(connection, "roj", from_language_code="ku", to_language_code="tr")
        self.assertEqual(len(directed), 1)
        self.assertEqual(directed[0]["definition"], "gündüz")

        self.assertEqual(search(connection, "roj", to_language_code="de"), [])
        self.assertEqual(search(connection, "   "), [])
        connection.close()

    def test_build_match_strips_punctuation_and_prefixes_every_term(self):
        match, folded = build_match("Şev, roj!")
        self.assertEqual(folded, "sev, roj!")
        self.assertEqual(match, "sev* roj*")
        self.assertEqual(build_match("..."), ("", "..."))

    def test_filtered_query_plan_starts_from_fts_not_entries_scan(self):
        connection = build_memory_db([make_record()])
        sql, predicates = build_query("tirsik", "ku", "tr")
        self.assertEqual(predicates, ["tirsik", "ku", "tr"])
        plan = connection.execute(
            "EXPLAIN QUERY PLAN " + sql,
            ["sev*", *predicates, "sev", "sev%", 50, 0],
        ).fetchall()
        details = " ".join(str(row[-1]) for row in plan)
        self.assertTrue(details.lstrip().startswith("SCAN entries_fts"), details)
        connection.close()

    def test_search_paginates_with_limit_and_offset(self):
        connection = build_memory_db(
            [
                make_record(
                    source_ref=f"ref#{index}",
                    word=f"roj{index}",
                    word_folded=f"roj{index}",
                    definition="",
                )
                for index in range(5)
            ]
        )
        page1 = search(connection, "roj", limit=2, offset=0)
        page2 = search(connection, "roj", limit=2, offset=2)
        page3 = search(connection, "roj", limit=2, offset=4)
        self.assertEqual([row["word"] for row in page1], ["roj0", "roj1"])
        self.assertEqual([row["word"] for row in page2], ["roj2", "roj3"])
        self.assertEqual([row["word"] for row in page3], ["roj4"])
        self.assertEqual(search(connection, "roj", limit=2, offset=10), [])
        connection.close()


class BuildDatabaseTests(unittest.TestCase):
    def test_build_database_with_tirsik_fixture_writes_manifest_and_search_index(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            tirsik_db = tmp_path / "tirsik.db"
            source = sqlite3.connect(tirsik_db)
            source.executescript(
                """
                CREATE TABLE entries (
                    id INTEGER PRIMARY KEY,
                    word TEXT,
                    content TEXT,
                    url TEXT,
                    from_lang INTEGER,
                    to_lang INTEGER
                );
                INSERT INTO entries VALUES
                    (1, 'roj', '<b>gündüz</b><br>gün', 'roj-slug', 0, 3),
                    (2, 'şev', '<i>gece</i>', 'sev-slug', 0, 3);
                """
            )
            source.commit()
            source.close()

            output = tmp_path / "dictionary.db"
            manifest_path = tmp_path / "dictionary_manifest.json"
            args = Namespace(
                out=str(output),
                manifest=str(manifest_path),
                cache_dir=str(tmp_path / "cache"),
                tirsik_db=str(tirsik_db),
                github_ref="test-ref",
                skip_github=True,
                skip_tirsik=False,
                max_github_files=None,
                force=True,
            )
            manifest = build_database(args)

            self.assertEqual(manifest["schema_version"], 2)
            self.assertEqual(manifest["search_index"], "fts4(word_folded)")
            self.assertEqual(manifest["total_entries"], 2)
            self.assertEqual(manifest["source_counts"]["tirsik"], 2)
            self.assertEqual(manifest["pipeline_input_counts"]["tirsik"], 2)
            self.assertEqual(manifest["directions"], [{"from": "ku", "to": "tr"}])
            self.assertTrue(manifest["tirsik_license_warning"])

            disk_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertEqual(disk_manifest["database_sha256"], manifest["database_sha256"])
            self.assertEqual(
                hashlib.sha256(output.read_bytes()).hexdigest(),
                manifest["database_sha256"],
            )

            connection = sqlite3.connect(output)
            rows = search(connection, "sev")
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["word"], "şev")
            self.assertEqual(rows[0]["definition"], "gece")
            self.assertEqual(rows[0]["from_language_code"], "ku")
            self.assertEqual(rows[0]["to_language_code"], "tr")
            assertion = connection.execute(
                "SELECT COUNT(*) FROM entries_fts WHERE entries_fts MATCH 'gece*'"
            ).fetchone()[0]
            self.assertEqual(assertion, 0)
            connection.close()


if __name__ == "__main__":
    unittest.main()
