# Release data

Files larger than GitHub's 100 MB limit are stored as numbered chunks under
`data/parts/` (45 MiB each, last chunk smaller). Reassemble them from the
project root:

```powershell
python data/join_data.py              # all artifacts
python data/join_data.py dictionary   # only one artifact
python data/join_data.py --verify     # verify already assembled files
```

`join_data.py` checks both the byte size and the SHA-256 of every file.

| Artifact | Chunks | Assembled size | SHA-256 | Restored destination(s) |
|---|---:|---:|---|---|
| `ferheng.db` | 5 | 210,427,904 | `16ef0de3cecaacf253d40b3bcb3cc92014d6766ae316535b32ec0a117eec5443` | `ferheng.db` |
| `dictionary.db` | 7 | 321,966,080 | `78f5ecf0a249aea7967abe381e6319f8c7c93bdd66ae01d9f4db67c07b3d0868` | `artifacts/dictionary.db`, `android/app/src/main/assets/database/dictionary.db` |
| `app-debug.apk` | 3 | 116,996,562 | `767f588225a9272c68931a8ad33b4d7513b739256c60e7c856bd072f804a8d29` | `android/app/build/outputs/apk/debug/app-debug.apk` |
| `gradle-8.11.1.zip` | 3 | 136,920,070 | `f397b287023acdba1e9f6fc5ea72d22dd63669d59ed4a289a29b1a76eee151c6` | `.tools/gradle.zip` |

The two `dictionary.db` destinations are byte-identical, so the same chunks
restore both.

## Notes

- `ferheng.db` is the Tirsik.net scrape snapshot (480,015 rows).
- `dictionary.db` is the combined release database (1,015,139 entries, 722,401
  distinct words) built from `ferheng.db` and the pinned Kurdish-Tech source.
- `sources/` (committed directly, no chunks) holds the cached Kurdish-Tech JSON
  chunks for commit `81cf23f06109dc5521d570a2b33e746435b77484`.
- Tirsik redistribution permission has not been verified; see the licensing
  section in the root `README.md`.
- Rebuild chunks after regenerating a file with:

  ```powershell
  python -c "from pathlib import Path; data = Path('ferheng.db').read_bytes(); [Path(f'data/parts/ferheng.db.{i+1:03d}').write_bytes(data[i*47185920:(i+1)*47185920]) for i in range((len(data)+47185919)//47185920)]"
  ```
