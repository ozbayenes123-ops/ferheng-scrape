Run the data pipeline and copy its output here:

python pipeline/build_dictionary_db.py --force
Copy-Item artifacts/dictionary.db android/app/src/main/assets/database/dictionary.db -Force

Keep artifacts/dictionary_manifest.json beside the generated database. The
Android build reads its database_sha256 value and uses it to refresh an older
installed database on the next app start.

The app can start without this file for UI development, but it will show an
empty-data message until the release database is copied into this directory.
