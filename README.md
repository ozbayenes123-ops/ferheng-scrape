# Ferheng: Kurdish Dictionary and Android App

This project collects Kurdish dictionary data, builds a single offline SQLite
database, and provides a native Android application for searching it.

The project has two data sources:

- [Tirsik Ferheng](https://tirsik.net/index.php/ferheng): multilingual
  translations and language-direction entries.
- [Kurdish-Tech/kurdish-tech.github.io](https://github.com/Kurdish-Tech/kurdish-tech.github.io):
  Wîkîferheng/Wiktionary-based Kurmancî, Soranî and Zazakî definitions.

## Current Status

The data pipeline and the first Android MVP are implemented.

| Component | Status |
|---|---|
| Tirsik scraper | Working snapshot with resume and parallel workers |
| Kurdish-Tech importer | Working; pinned Git commit |
| Combined SQLite database | Built and validated |
| SQLite FTS search | Working |
| Android Compose app | MVP implemented |
| Offline search | Implemented |
| Source filter | Implemented |
| Language-direction filter | Implemented |
| Favorites and history | Not implemented yet |
| Android APK build | Debug APK built and stored chunked in `data/parts/`; signed release not configured |

## Data Snapshot

The current local Tirsik snapshot contains:

| Metric | Value |
|---|---:|
| Raw Tirsik rows | 480,015 |
| Raw distinct words | 381,881 |
| Completed progress rows | 15,132 |
| Two-letter seed prefixes | 676 |

The generated combined release database contains:

| Source | Source objects/rows | Release rows | Distinct normalized words |
|---|---:|---:|---:|
| Kurdish-Tech/Wîkîferheng | 456,639 | 535,124 gloss rows | 448,616 |
| Tirsik | 480,015 rows | 480,015 | 376,334 |
| **Total** | | **1,015,139** | **722,401** |

Kurdish-Tech has more release rows than source objects because an entry can
contain multiple glosses. The pipeline stores one searchable row per gloss.

### Tirsik completeness warning

The Tirsik endpoint is a full-text search endpoint, not a strict word-prefix
endpoint. For example, a `kirin` query can return entries such as `kortalî
kirin` and `kehanet kirin`. Splitting a query into `kirina`, `kirinb`, and
similar children therefore cannot guarantee complete coverage.

The current `ferheng.db` is useful for development and search experiments, but
it must not be described as an exhaustive Tirsik export until an official export,
strict word-field endpoint, or another complete acquisition method is verified.
`percent_done.py` measures completed progress rows, not dictionary coverage.

The Tirsik redistribution license has also not been verified. This is a release
blocker for a public Play Store build that bundles the Tirsik data.

## Project Structure

```text
ferheng_scrape/
  scraper.py                         Tirsik single-worker scraper
  parallel_run.py                    Tirsik multi-worker launcher
  ferheng.db                         Local Tirsik snapshot
  pipeline/
    build_dictionary_db.py           Combined SQLite/FTS builder
    test_build_dictionary_db.py      Pipeline tests
    README.md                        Pipeline-specific instructions
  artifacts/
    dictionary.db                    Generated release database
    dictionary_manifest.json         Build metadata and checksums
  sources/                            Cached pinned GitHub chunks
  android/
    app/                              Kotlin/Compose Android app
    app/src/main/assets/database/
      dictionary.db                  Offline database asset
```

### Release data in the repository

Large files are committed as 45 MiB chunks under `data/parts/` so every piece
stays under GitHub's 100 MB file limit: `ferheng.db`, `dictionary.db` (restores
both `artifacts/dictionary.db` and the Android asset), `app-debug.apk` and
`gradle-8.11.1.zip`. Reassemble and verify them with:

```powershell
python data/join_data.py
```

`sources/` (cached Kurdish-Tech chunks) and `artifacts/dictionary_manifest.json`
are committed directly. Not committed: `android/app/build/` intermediates,
`android/.gradle/`, `.tools/` extracted distribution, `local.properties` and
`*.log` files. See `data/README.md` for sizes and SHA-256 checksums.

## Data Pipeline

The pipeline preserves source identity. Records are not merged only because
their displayed word is equal; the same word can legitimately have different
parts of speech, definitions, sources, or language directions.

The release database contains:

```text
metadata
sources
entries
entries_fts
```

`entries` stores the displayed word, a tolerant Unicode search key, source
reference, language codes, part of speech, and plain-text definition. Tirsik
HTML is sanitized into text for the first Android version. The original `raw`
JSON column is intentionally not copied into the release database.

`entries_fts` is an external-content FTS4 index. The index stores searchable
tokens while result details are read from `entries`, reducing the release size.

### Build the database

Install Python dependencies:

```powershell
pip install -r requirements.txt
```

Run the pipeline tests:

```powershell
python -m unittest discover -s pipeline -p "test_*.py" -v
```

Build the combined database:

```powershell
python pipeline/build_dictionary_db.py --force
```

The default build imports the local `ferheng.db` and downloads the pinned
Kurdish-Tech commit:

```text
81cf23f06109dc5521d570a2b33e746435b77484
```

The command creates:

- `artifacts/dictionary.db`
- `artifacts/dictionary_manifest.json`
- cached source chunks under `sources/`

Useful options:

```powershell
python pipeline/build_dictionary_db.py --skip-tirsik --force
python pipeline/build_dictionary_db.py --skip-github --force
python pipeline/build_dictionary_db.py --max-github-files 1 --force
```

The last command is a small download smoke test and is not a complete build.

Copy the generated database into the Android asset directory:

```powershell
Copy-Item artifacts/dictionary.db android/app/src/main/assets/database/dictionary.db -Force
```

## Android Application

The Android application is a native Kotlin and Jetpack Compose project under
`android/`. It uses the local SQLite database directly and does not need an API
server at runtime.

### Implemented MVP

- Search by word using SQLite FTS4.
- Unicode-tolerant search for Kurdish diacritics and Arabic-script variants.
- Source filters for Wîkîferheng and Tirsik.
- Language-direction filters such as Kurmancî → Türkçe.
- Search result cards with word, definition, part of speech, source, and direction.
- Source and license information dialog.
- Empty-data state for development builds without a database asset.
- Atomic first-launch database installation so an interrupted copy does not
  leave a partial database.

### Offline behavior

After the database is packaged and installed:

- Search runs entirely on the device.
- Filters run entirely on the device.
- No runtime request is made to Tirsik, GitHub, or another API.
- The application can be used without an internet connection.

The data pipeline itself requires internet access when downloading the pinned
Kurdish-Tech source. A Play Store install-time asset pack can keep the released
application offline after installation. An on-demand asset pack would require
internet access on first data download and is not fully offline from first use.

### Android prerequisites

- Android Studio or the command-line Android SDK 35
- JDK 17 or newer (JDK 21 tested)
- Gradle 8.11.1 via the Gradle wrapper included in `android/`; an offline copy
  of the distribution is stored chunked in `data/parts/`

Build the debug APK:

```powershell
cd android
.\gradlew.bat assembleDebug
```

The wrapper downloads the Gradle 8.11.1 distribution and Android dependencies
on first use. A prebuilt debug APK is stored chunked in `data/parts/`; restore
it from the project root with `python data/join_data.py`.

## Package Size

The current release database is:

| Measurement | Size |
|---|---:|
| SQLite file | 321,966,080 bytes, approximately 322 MB decimal |
| SQLite file in binary MiB | approximately 307 MiB |
| Deflate test archive | 89,427,871 bytes, approximately 89.4 MB decimal |

The final compressed download size depends on Android App Bundle and Play Asset
Delivery packaging. A practical estimate is approximately 95–110 MB for the
downloaded application data plus the application code. The installed device
storage requirement is higher because Android needs the local SQLite copy; at
least 330 MB should be reserved, and approximately 400 MB or more may be needed
temporarily during first installation/copying.

## Testing and Validation

The current checks include:

- Three Python pipeline unit tests passing.
- Python bytecode compilation passing for pipeline files.
- SQLite `PRAGMA integrity_check` returning `ok`.
- Asset and artifact SHA-256 checksums matching.
- FTS search against the generated 1-million-row database.
- Language-direction search against real Tirsik entries.
- Android XML resource and manifest parsing.

The Android debug APK build has been validated on the development machine; a
signed release build remains to be done.

## Tirsik Scraper

The scraper uses the endpoint:

```text
/index.php/ferheng/search?query=...&pair=herziman
```

It supports:

- SQLite checkpoint/resume through `progress`.
- Shared worker claims through `claim`.
- Parallel workers through `parallel_run.py`.
- Exponential backoff.
- Jina AI Reader fallback for rate limits and connection failures.
- Failed-prefix tracking through `failed_prefixes`.

Start a five-worker development run:

```powershell
python parallel_run.py -w 5
```

Check the scraper state:

```powershell
python scraper.py --status
python parallel_run.py --status
```

The scraper output should be treated as a snapshot, not an exhaustive export,
until the completeness issue described above is resolved.

## Language Mapping

Tirsik language IDs used by the pipeline:

| ID | Language | App code |
|---:|---|---|
| 0 | Kurmancî | `ku` |
| 1 | Zazakî | `zza` |
| 2 | Soranî | `sor` |
| 3 | Türkçe | `tr` |
| 4 | English | `en` |
| 5 | Deutsch | `de` |
| 6 | Русский | `ru` |
| 7 | 한국어 | `ko` |
| 8 | Esperanto | `eo` |

## Licenses and Attribution

The Kurdish-Tech repository describes its code as MIT licensed and its
dictionary data as CC BY-SA 4.0 + GFDL, sourced from Wîkîferheng/Wiktionary
contributors. The Android app includes a source/license information screen.

Tirsik licensing and redistribution permission are not currently established.
They must be resolved before bundling the Tirsik snapshot in a public release.

## Roadmap

- Resolve Tirsik completeness and redistribution permission.
- Produce a signed release build (AAB) and Play Asset Delivery packaging.
- Add favorites and search history with local persistence.
- Add detail pages, copy/share actions, and source links.
- Add Play Asset Delivery for the large database.
- Add Android instrumentation and performance tests.
- Add Turkish/Kurmancî interface language selection.
- Prepare signed Play Store release.
