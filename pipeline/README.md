# Ferheng Data Pipeline

This pipeline creates the read-only SQLite database used by the Android app.
It imports the pinned Kurdish-Tech/Wiktionary chunks and the local `ferheng.db`
snapshot without merging records solely by displayed word.

## Smoke test

```bash
python -m unittest discover -s pipeline -p "test_*.py" -v
python pipeline/build_dictionary_db.py --skip-github --max-github-files 0 --out artifacts/test.db --manifest artifacts/test.json --force
```

The second command is only useful for checking a Tirsik-only build. It does
not make the Tirsik snapshot complete.

## Full build

```bash
python pipeline/build_dictionary_db.py --force
```

Outputs:

- `artifacts/dictionary.db`
- `artifacts/dictionary_manifest.json`
- cached upstream chunks under `sources/`

`make db` runs the build and copies the database into the Android assets.

## Search contract

- `word_folded` is the only FTS4 column; definitions are not indexed, so a
  query like `gece` does not match every entry whose definition contains it.
- Every folded term is a prefix query joined with AND (`sev u` → `sev* u*`).
- Ranking: exact folded match, then folded prefix match, then alphabetical.
- The FTS table is the outer join side (`CROSS JOIN entries`); without it
  SQLite can pick a full `entries` scan for filtered queries (measured 6.6 s
  vs 0.05 s on the 1M-row database).
- `directions` metadata stores the DISTINCT language pairs at build time so
  the app does not scan 480k rows on startup.

Check a built database from the terminal with the same SQL the app uses:

```bash
python pipeline/search_db.py roj --limit 5
python pipeline/search_db.py kirin --source tirsik --from-code ku --to-code tr
```

The Tirsik source is marked with a redistribution warning in the manifest.
Verify permission or licensing before publishing a release that bundles it.
