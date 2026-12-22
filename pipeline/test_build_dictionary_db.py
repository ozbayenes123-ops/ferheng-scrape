import sqlite3
import unittest

from build_dictionary_db import build_fts, html_to_text, initialize_database, insert_records, normalize_search


class DictionaryBuilderTests(unittest.TestCase):
    def test_search_normalization_preserves_display_separately(self):
        self.assertEqual(normalize_search("Şev û Roj"), "sev u roj")
        self.assertEqual(normalize_search("  كوردی  "), "كوردي")

    def test_html_to_text_removes_markup_and_keeps_breaks(self):
        self.assertEqual(html_to_text("<i>roj</i><br />av &amp; ber"), "roj\nav & ber")

    def test_schema_and_fts_accept_both_sources(self):
        connection = sqlite3.connect(":memory:")
        initialize_database(connection)
        insert_records(
            connection,
            [
                {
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
                    "definition": "şev",
                },
                {
                    "source": "tirsik",
                    "source_ref": "1",
                    "word": "şev",
                    "word_folded": "sev",
                    "language_code": "ku",
                    "from_language_code": "ku",
                    "to_language_code": "tr",
                    "pos": "",
                    "pos_title": "",
                    "definition_ordinal": 0,
                    "definition": "gece",
                },
            ],
        )
        build_fts(connection)
        count = connection.execute("SELECT COUNT(*) FROM entries_fts WHERE entries_fts MATCH 'sev*'").fetchone()[0]
        self.assertEqual(count, 2)
        self.assertEqual(connection.execute("SELECT COUNT(*) FROM entries").fetchone()[0], 2)
        connection.close()


if __name__ == "__main__":
    unittest.main()
