The Android build expects dictionary.db in this directory.

From the project root, either download the release database or build it:

    python data/fetch_data.py dictionary
    # or
    make db

Keep artifacts/dictionary_manifest.json beside the generated database. The
Android build reads its database_sha256 value and uses it to refresh an older
installed database on the next app start.

The app can start without this file for UI development, but it will show an
empty-data message until the release database is copied into this directory.
