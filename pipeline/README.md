# Ferheng Data Pipeline

This pipeline creates the read-only SQLite database used by the Android app.
It imports the pinned Kurdish-Tech/Wiktionary chunks and the local `ferheng.db`
snapshot without merging records solely by displayed word.

## Smoke test

```powershell
python -m unittest discover -s pipeline -p "test_*.py"
python pipeline/build_dictionary_db.py --skip-github --max-github-files 0 --out artifacts/test.db --manifest artifacts/test.json --force
```

The second command is only useful for checking a Tirsik-only build. It does
not make the Tirsik snapshot complete.

## Full build

```powershell
python pipeline/build_dictionary_db.py --force
```

Outputs:

- `artifacts/dictionary.db`
- `artifacts/dictionary_manifest.json`
- cached upstream chunks under `sources/`

Copy the generated database to:

```powershell
Copy-Item artifacts/dictionary.db android/app/src/main/assets/database/dictionary.db -Force
```

The Tirsik source is marked with a redistribution warning in the manifest.
Verify permission or licensing before publishing a release that bundles it.
