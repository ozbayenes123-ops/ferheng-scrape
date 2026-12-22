# Ferheng Android

Native Kotlin/Jetpack Compose MVP for the offline Kurdish dictionary.

## Data asset

The app expects `app/src/main/assets/database/dictionary.db`. Generate it from
the project root:

```powershell
python pipeline/build_dictionary_db.py --force
Copy-Item artifacts/dictionary.db android/app/src/main/assets/database/dictionary.db -Force
```

The current release database contains both sources and is intentionally large.
For Google Play, move the database into an install-time or fast-follow asset
pack before publishing. The app code already treats the database as a bundled
read-only asset, so this packaging change does not change the search layer.

The app uses the `database_sha256` value from
`artifacts/dictionary_manifest.json` as the installed asset version. When that
value changes, the next app process atomically replaces the old local database.
Generate the database and copy the generated database before building the
Android module.

## Build prerequisites

- Android Studio with Android SDK 35
- JDK 17 or newer
- Gradle/Gradle wrapper

The current development machine has Java 21 but does not yet have Android SDK,
Gradle, or ADB installed, so the project has been checked with the data
pipeline and SQLite tests but not assembled locally yet.
