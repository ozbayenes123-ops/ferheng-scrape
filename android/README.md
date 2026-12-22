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

- Android Studio with Android SDK 35 (or the command-line Android SDK)
- JDK 17 or newer (JDK 21 tested)
- Gradle 8.11.1 through the included wrapper (`gradlew.bat` / `gradlew`); the
  wrapper downloads the distribution on first use, and an offline copy of the
  zip is stored chunked in `../data/parts/`

Build the debug APK:

```powershell
.\gradlew.bat assembleDebug
```

A prebuilt debug APK is stored in `../data/parts/app-debug.apk.*`; restore it
from the project root with `python data/join_data.py`.
