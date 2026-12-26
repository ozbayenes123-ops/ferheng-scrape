# Ferheng: Kurdish Dictionary and Android App

This project collects Kurdish dictionary data, builds a single offline SQLite
database, and provides a native Android application for searching it.

The project has two data sources:

- [Tirsik Ferheng](https://tirsik.net/index.php/ferheng): multilingual
  translations and language-direction entries.
- [Kurdish-Tech/kurdish-tech.github.io](https://github.com/Kurdish-Tech/kurdish-tech.github.io):
  Wîkîferheng/Wiktionary-based Kurmancî, Soranî and Zazakî definitions.

## Current Status

| Component | Status |
|---|---|
| Tirsik scraper | Working snapshot with resume and parallel workers |
| Kurdish-Tech importer | Working; pinned Git commit |
| Combined SQLite database | Built and validated (251.2 MB, 1,015,139 rows) |
| SQLite FTS4 search | Word-prefix search on folded text; fast filtered queries |
| Android Compose app | 0.7.0: editorial UI (Fraunces/Manrope, paper & ink), Türkçe/Kurdî interface, filter sheet, F monogram logo, pagination, history, favorites |
| Release build | R8 minification + resource shrinking; signing via env vars |
| Data distribution | GitHub Release assets (`data-v1`) via `data/fetch_data.py` |
| Play Store packaging | Signed AAB, Play Asset Delivery: pending |

## Quick Start (Linux)

Prerequisites:

- Python 3.10+ and `make`
- JDK 21 (`sudo pacman -S jdk21-openjdk` on Arch/CachyOS)
- Android SDK 35 in `~/Android/Sdk`: run `scripts/setup-android-sdk.sh`

```bash
make setup-python   # create .venv and install pipeline dependencies
make data           # download ferheng.db and dictionary.db from the data-v1 release
make test           # 11 pipeline tests + 7 Android JVM unit tests
make apk            # debug APK -> android/app/build/outputs/apk/debug/app-debug.apk
```

To rebuild the database from sources instead of downloading it, use `make db`
(requires `ferheng.db` from `make data` and network access or `sources/` cache
for the pinned Kurdish-Tech commit).

## Data Snapshot

The current Tirsik snapshot contains:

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
Scraper progress rows measure fetched prefixes, not dictionary coverage.

The Tirsik redistribution license has also not been verified. This is a release
blocker for a public Play Store build that bundles the Tirsik data.

## Project Structure

```text
ferheng-scrape/
  Makefile                           Linux task runner (setup, data, test, db, apk, release)
  requirements.txt                   Pipeline Python dependency (requests)
  scripts/setup-android-sdk.sh       Installs Android SDK 35 into ~/Android/Sdk
  scraper/
    scraper.py                       Tirsik single-worker scraper
    parallel_run.py                  Tirsik multi-worker launcher (shared claim queue)
  pipeline/
    build_dictionary_db.py           Combined SQLite/FTS builder
    search_db.py                     CLI search using the Android SQL contract
    test_build_dictionary_db.py      Pipeline/search tests
    README.md                        Pipeline-specific instructions
  data/
    artifacts.json                   Release asset metadata (size + SHA-256)
    fetch_data.py                    Downloads and verifies release assets
    README.md                        Data file instructions
  artifacts/
    dictionary_manifest.json         Build metadata and checksums
  android/
    app/                             Kotlin/Compose Android app (v0.2.0)
    app/src/main/assets/database/    Offline database asset (built/fetched, not tracked)
```

Not tracked in Git: `ferheng.db`, `sources/`, `artifacts/dictionary.db`, the
Android database asset, `.venv/`, Gradle build outputs, `local.properties` and
`*.log` files.

### Release data

The two large database artifacts (`ferheng.db`, 210.4 MB and `dictionary.db`,
251.2 MB) are attached to the `data-v1` GitHub release. `data/fetch_data.py`
downloads them and verifies size + SHA-256 from `data/artifacts.json`. The
repository previously stored them as 45 MiB chunks under `data/parts/`; those
chunks are no longer part of the working tree (older commits still contain
them until history is rewritten).

## Data Pipeline

The pipeline preserves source identity. Records are not merged only because
their displayed word is equal; the same word can legitimately have different
parts of speech, definitions, sources, or language directions.

The release database contains:

```text
metadata          totals, source counts, precomputed directions, build refs
sources           source names, licenses, attribution
entries           displayed word, folded search key, source ref, languages, pos, definition
entries_fts       external-content FTS4 index on word_folded only
```

`entries` stores the displayed word, a tolerant Unicode search key, source
reference, language codes, part of speech, and plain-text definition. Tirsik
HTML is sanitized into text. The original `raw` JSON column is not copied into
the release database.

`entries_fts` indexes only `word_folded` (a single FTS4 column using external
content). Dropping definition/pos tokens cut ~71 MB from the database and made
word search much faster (66.3 MB gzipped vs 89.4 MB). Search edges:

- Query terms are folded with `normalize_search`, stripped to `[L N _]`, and
  turned into prefix terms joined with AND (`sev u` → `sev* u*`).
- Ranking: exact folded match, then folded prefix, then alphabetical.
- The query joins `entries_fts CROSS JOIN entries` so SQLite keeps FTS as the
  outer loop; with the previous plain `JOIN`, filtered queries scanned the
  whole entries table (6.6 s vs 0.05 s on the 1M-row database).
- `directions` metadata is precomputed at build time, removing a 480k-row
  `GROUP BY` scan on app startup.
- The Android client and `pipeline/search_db.py` share the same SQL and
  ranking; pipeline tests assert the query plan starts from `entries_fts`.

### Build the database

```bash
make setup-python
make test-python
make data        # fetches ferheng.db snapshot needed for a rebuild
make db          # builds artifacts/dictionary.db + manifest, copies the Android asset
```

The default build imports the local `ferheng.db` and downloads the pinned
Kurdish-Tech commit `81cf23f06109dc5521d570a2b33e746435b77484` (cached under
`sources/`). Useful options:

```bash
python pipeline/build_dictionary_db.py --skip-tirsik --force
python pipeline/build_dictionary_db.py --skip-github --force
python pipeline/build_dictionary_db.py --max-github-files 1 --force
```

Search the built database from the terminal:

```bash
python pipeline/search_db.py roj --limit 5
python pipeline/search_db.py kirin --source tirsik --from-code ku --to-code tr
```

## Android Application

The Android application is a native Kotlin and Jetpack Compose project under
`android/`. It uses the local SQLite database directly and does not need an API
server at runtime.

### Implemented features

- Word search using SQLite FTS4 with prefix matching, ranked exact > prefix >
  alphabetical; "Daha fazla göster" pagination in 50-row pages.
- Unicode-tolerant search for Kurdish diacritics and Arabic-script variants.
- Search bar with an adjacent filter button; source (Tümü / Wîkîferheng /
  Tirsik) and language-direction filters open in a bottom sheet, with
  removable active-filter chips directly under the search row.
- Results start immediately under the search bar (no filter rows in between),
  following the pattern of Aard2, QuickDic, TDK Sözlük and Kurdish-Tech/ferheng.
- Editorial dictionary entries: Fraunces serif headword, amber part-of-speech
  pill, tracked source tag, hairline dividers, numbered senses for multi-line
  definitions, expandable text, bookmark favorite, copy and open-source actions.
- Home screen with recent search chips and a 31-letter Kurdish alphabet rail
  for one-tap prefix search.
- Fonts: Fraunces (display serif) and Manrope (UI/body), SIL Open Font License
  1.1; amber focus/active accents and paper & ink palette in light/dark themes.
- Interface language selector in the About dialog: Türkçe or Kurdî (Kurmancî),
  applied via per-app locale (`values-ku`) on `MainActivity.attachBaseContext`
  and stored in SharedPreferences.
- Favorites dialog (tap a favorite to search it again) and recent searches
  (max 10), stored locally with SharedPreferences.
- Modern F monogram brand: adaptive launcher icon with gradient background,
  amber middle bar, monochrome themed-icon layer and matching in-app tile.
- Lightweight input path for fast keyboard response: `BasicTextField`, a single
  `safeDrawingPadding()` inset layer, no Scaffold/TopAppBar/OutlinedTextField
  wrappers, no IME reads in composition, `adjustResize`, and flat entry rows
  without elevation or intrinsic measurement.
- Source/license information dialog and empty-data state.
- Atomic first-launch database installation with a SHA-based version marker so
  an interrupted copy never leaves a partial database.

### Offline behavior

After the database is packaged and installed, search and filters run entirely
on the device; no runtime request is made to Tirsik, GitHub, or another API.

### Build

```bash
cd android
./gradlew testDebugUnitTest assembleDebug
```

or from the project root: `make test-android`, `make apk`.

Prebuilt debug APKs are attached to GitHub Releases (`v0.7.0` is the current
build).

Release builds enable R8 minification and resource shrinking and are signed
when these variables are set (otherwise the APK is unsigned):

```bash
export FERHENG_KEYSTORE=/path/to/release.keystore
export FERHENG_KEYSTORE_PASSWORD=...
export FERHENG_KEY_ALIAS=...
export FERHENG_KEY_PASSWORD=...
make release   # bundleRelease + assembleRelease
```

## Package Size

| Measurement | Size |
|---|---:|
| SQLite file | 251,199,488 bytes, approximately 251.2 MB decimal |
| SQLite file in binary MiB | approximately 239.6 MiB |
| Gzip -6 archive | 66,281,110 bytes, approximately 66.3 MB decimal |

The final compressed download size depends on Android App Bundle and Play Asset
Delivery packaging. A practical estimate is roughly 70–85 MB for the downloaded
application data plus the application code. The installed device storage
requirement is higher because Android needs the local SQLite copy; at least
260 MB should be reserved, and ~350 MB or more may be needed temporarily during
first installation/copying.

Debug APK with the bundled database is ~86 MB; the R8-minified unsigned release
APK is ~64 MB.

## Testing and Validation

Validated on Linux (CachyOS, JDK 21, Android SDK 35, Python 3.14):

- 11 Python pipeline tests: normalization, HTML cleanup, FTS schema,
  word-only indexing, ranking, filters, pagination, query-plan regression,
  end-to-end build.
- 7 Android JVM unit tests: search normalizer parity, history merge/cap logic.
- SQLite `PRAGMA integrity_check` returns `ok`; 1,015,139 rows indexed in FTS.
- Asset and artifact SHA-256 checksums match `data/artifacts.json` and
  `artifacts/dictionary_manifest.json`.
- `search_db.py` verified against the 1M-row database, including filtered
  queries (0.05 s).
- `./gradlew testDebugUnitTest assembleDebug assembleRelease` successful
  (release passes `lintVitalRelease`, R8 and resource shrinking).

A signed release AAB and Play Asset Delivery packaging remain to be done.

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

```bash
python scraper/parallel_run.py -w 5
```

Check the scraper state:

```bash
python scraper/scraper.py --status
python scraper/parallel_run.py --status
```

The scraper writes `ferheng.db` in the project root and treats its output as a
snapshot, not an exhaustive export, until the completeness issue above is
resolved.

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

The repository `LICENSE` (MIT) covers the source code. Bundled fonts
(Fraunces, Manrope) are under the SIL Open Font License 1.1; license texts are
in `android/app/src/main/assets/licenses/`. The dictionary data is licensed
separately:

- Kurdish-Tech/Wîkîferheng: the upstream repository describes its code as MIT
  and its dictionary data as CC BY-SA 4.0 + GFDL, sourced from
  Wîkîferheng/Wiktionary contributors. The Android app includes a source/license
  information screen. Redistributing the combined database carries the
  share-alike obligations of CC BY-SA.
- Tirsik: licensing and redistribution permission are not established. They
  must be resolved before bundling the Tirsik snapshot in a public release.

## Roadmap

- Resolve Tirsik completeness and redistribution permission.
- Produce a signed release build (AAB) and Play Asset Delivery packaging.
- Add detail pages and share actions.
- Add result pagination or "load more" beyond the current 50-result limit.
- Add Android instrumentation and performance tests.
- Add Turkish/Kurmancî interface language selection.
- Prepare signed Play Store release.
