# Release data

Large data files are stored as assets of the GitHub release `data-v1` instead
of being committed to Git. Download and verify them from the project root:

```bash
python data/fetch_data.py dictionary   # artifacts/dictionary.db + Android asset
python data/fetch_data.py ferheng      # Tirsik snapshot used to rebuild the DB
python data/fetch_data.py all
python data/fetch_data.py --verify     # verify existing files only
```

`fetch_data.py` checks both the byte size and the SHA-256 of every file before
it writes the destinations. The expected values live in `artifacts.json`.

| Artifact | File | Size (bytes) | SHA-256 | Destination(s) |
|---|---|---:|---|---|
| `ferheng` | `ferheng.db` | 210,427,904 | `16ef0de3cecaacf253d40b3bcb3cc92014d6766ae316535b32ec0a117eec5443` | `ferheng.db` |
| `dictionary` | `dictionary.db` | 251,199,488 | `a056ce037f1dbd297f410cbd6be1bf50d1b069a9b4a9ba7c68a2928fb4e15e31` | `artifacts/dictionary.db`, `android/app/src/main/assets/database/dictionary.db` |

The two `dictionary.db` destinations are byte-identical, so one download
restores both.

## Notes

- `ferheng.db` is the Tirsik.net scrape snapshot (480,015 rows).
- `dictionary.db` is the combined release database (1,015,139 entries, 722,401
  distinct words) built from `ferheng.db` and the pinned Kurdish-Tech source.
  Release assets are built by `make db`; update `artifacts.json` whenever the
  database changes.
- The Kurdish-Tech source cache (`sources/`) is downloaded on demand by the
  pipeline and is not tracked in Git.
- Tirsik redistribution permission has not been verified; see the licensing
  section in the root `README.md`.
