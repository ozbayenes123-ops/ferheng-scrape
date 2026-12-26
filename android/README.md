# Ferheng Android

Native Kotlin/Jetpack Compose client for the offline Kurdish dictionary.

## Data asset

The app expects `app/src/main/assets/database/dictionary.db`. From the project
root, either download the release database or build it:

```bash
python data/fetch_data.py dictionary
# or
make db
```

`make db` runs the pipeline and copies the result into the asset directory.
The app reads `database_sha256` from `artifacts/dictionary_manifest.json` as the
installed asset version; when the value changes the next app process atomically
replaces the old local database on the device.

The current database is large (~240 MiB). For Google Play, move it into an
install-time or fast-follow asset pack before publishing. The app already
treats the database as a bundled read-only asset, so the search layer does not
change.

## Build prerequisites (Linux)

- Android SDK 35 with build-tools 35 (`scripts/setup-android-sdk.sh` installs it
  into `~/Android/Sdk`)
- JDK 17+ (JDK 21 tested; `sudo pacman -S jdk21-openjdk` on Arch/CachyOS)
- Gradle 8.11.1 through the included `./gradlew` wrapper

Build and test:

```bash
ANDROID_HOME=$HOME/Android/Sdk ./gradlew testDebugUnitTest assembleDebug
# or from the project root
make test-android
make apk
```

APK output: `app/build/outputs/apk/debug/app-debug.apk`.

## Release build

Release builds enable R8 minification and resource shrinking. They are signed
only when all signing variables are provided:

```bash
export FERHENG_KEYSTORE=/path/to/release.keystore
export FERHENG_KEYSTORE_PASSWORD=...
export FERHENG_KEY_ALIAS=...
export FERHENG_KEY_PASSWORD=...
make release   # bundleRelease + assembleRelease
```

Without those variables the release build is unsigned (useful for R8 checks).

## Implemented features

- Offline FTS4 word search with tolerant Unicode folding and prefix queries.
- 50-row pagination ("Daha fazla göster") over the full result set.
- Search bar with an adjacent filter button; source and language-direction
  filters open in a bottom sheet, active filters show as removable chips.
- Results start directly under the search bar.
- Editorial entry list: Fraunces headword, amber POS pill, tracked source tag,
  hairline dividers, numbered senses, expandable definition, bookmark, copy and
  source link.
- Home screen with recent search chips and a Kurdish alphabet rail.
- Search history (local, max 10) and a favorites dialog with tap-to-search.
- Paper & ink interface in light/dark themes with bundled Fraunces + Manrope
  fonts (SIL OFL 1.1); no Scaffold/TopAppBar/OutlinedTextField wrappers.
- Interface language selector (Türkçe / Kurdî) in the About dialog, backed by
  `values-ku` resources, per-app locale in `MainActivity.attachBaseContext`,
  and a SharedPreferences preference that survives restarts.
- Adaptive F monogram launcher icon (gradient background, amber middle bar,
  monochrome layer) and matching in-app brand tile.
- Keyboard-friendly input path: `BasicTextField`, single `safeDrawingPadding()`
  inset layer, `adjustResize`, no IME reads in composition, flat rows without
  elevation or intrinsic measurement.
- Source/license dialog and empty-data state.
- Atomic first-launch database installation with a SHA-based version marker.
