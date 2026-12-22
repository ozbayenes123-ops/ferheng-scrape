package com.enesozbay.ferheng.data

import android.content.Context
import android.database.Cursor
import android.database.sqlite.SQLiteDatabase
import android.database.sqlite.SQLiteOpenHelper
import android.net.Uri
import com.enesozbay.ferheng.BuildConfig
import org.json.JSONArray
import java.io.File
import java.io.FileOutputStream
import java.io.IOException

data class DictionaryResult(
    val id: Long,
    val source: String,
    val word: String,
    val definition: String,
    val languageCode: String?,
    val fromLanguageCode: String?,
    val toLanguageCode: String?,
    val posTitle: String,
    val sourceUrl: String,
)

data class DictionaryStatus(
    val hasData: Boolean,
    val entryCount: Long,
    val distinctWordCount: Long,
    val dataVersion: String,
)

data class DictionaryDirection(
    val from: String,
    val to: String,
)

class DictionaryDatabase private constructor(context: Context) : SQLiteOpenHelper(
    context,
    DATABASE_NAME,
    null,
    DATABASE_VERSION,
) {
    private val appContext = context.applicationContext

    init {
        copyBundledDatabaseIfPresent()
    }

    override fun onCreate(db: SQLiteDatabase) {
        // This fallback keeps the UI usable before the generated release DB is copied.
        db.execSQL("CREATE TABLE IF NOT EXISTS metadata (key TEXT PRIMARY KEY NOT NULL, value TEXT NOT NULL)")
        db.execSQL("CREATE TABLE IF NOT EXISTS sources (code TEXT PRIMARY KEY NOT NULL, name TEXT NOT NULL, version TEXT NOT NULL, license TEXT NOT NULL, attribution TEXT NOT NULL)")
        db.execSQL(
            """
            CREATE TABLE IF NOT EXISTS entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source TEXT NOT NULL,
                source_ref TEXT NOT NULL,
                word TEXT NOT NULL,
                word_folded TEXT NOT NULL,
                language_code TEXT,
                from_language_code TEXT,
                to_language_code TEXT,
                pos TEXT NOT NULL DEFAULT '',
                pos_title TEXT NOT NULL DEFAULT '',
                definition_ordinal INTEGER NOT NULL DEFAULT 0,
                definition TEXT NOT NULL DEFAULT ''
            )
            """.trimIndent(),
        )
        db.execSQL("CREATE INDEX IF NOT EXISTS entries_word_folded_idx ON entries(word_folded)")
        db.execSQL("CREATE INDEX IF NOT EXISTS entries_source_idx ON entries(source)")
        db.execSQL("CREATE INDEX IF NOT EXISTS entries_language_idx ON entries(language_code, from_language_code, to_language_code)")
        try {
            db.execSQL("CREATE VIRTUAL TABLE IF NOT EXISTS entries_fts USING fts4(word_folded, content='entries')")
        } catch (_: Exception) {
            // Some old Android SQLite builds may not expose FTS4. LIKE fallback remains available.
        }
    }

    override fun onUpgrade(db: SQLiteDatabase, oldVersion: Int, newVersion: Int) {
        if (oldVersion < 2) {
            db.execSQL("DROP TABLE IF EXISTS entries_fts")
            try {
                db.execSQL("CREATE VIRTUAL TABLE IF NOT EXISTS entries_fts USING fts4(word_folded, content='entries')")
                db.execSQL("INSERT INTO entries_fts(entries_fts) VALUES('rebuild')")
            } catch (_: Exception) {
                // LIKE fallback remains available if FTS4 is missing.
            }
        }
    }

    fun status(): DictionaryStatus {
        val db = readableDatabase
        val entryCount = metadataLong(db, "total_entries") ?: scalarLong(db, "SELECT COUNT(*) FROM entries")
        val distinctWordCount = metadataLong(db, "distinct_words") ?: scalarLong(db, "SELECT COUNT(DISTINCT word) FROM entries")
        val version = scalarString(db, "SELECT value FROM metadata WHERE key = 'github_ref'")
            ?.trim('"')
            ?: "yerel veri"
        return DictionaryStatus(entryCount > 0, entryCount, distinctWordCount, version)
    }

    fun availableDirections(source: String? = null): List<DictionaryDirection> {
        val db = readableDatabase
        if (source == "kurdish-tech") return emptyList()
        metadataString(db, "directions")?.let { raw ->
            val parsed = runCatching {
                val array = JSONArray(raw)
                buildList {
                    for (index in 0 until array.length()) {
                        val item = array.getJSONObject(index)
                        add(DictionaryDirection(item.getString("from"), item.getString("to")))
                    }
                }
            }.getOrNull()
            if (parsed != null) return parsed
        }
        val selection = StringBuilder(
            "from_language_code IS NOT NULL AND to_language_code IS NOT NULL",
        )
        val args = mutableListOf<String>()
        if (source != null) {
            selection.append(" AND source = ?")
            args += source
        }
        return db.query(
            "entries",
            arrayOf("from_language_code", "to_language_code"),
            selection.toString(),
            args.toTypedArray(),
            "from_language_code, to_language_code",
            null,
            "from_language_code, to_language_code",
            null,
        ).use { cursor ->
            val from = cursor.getColumnIndexOrThrow("from_language_code")
            val to = cursor.getColumnIndexOrThrow("to_language_code")
            buildList {
                while (cursor.moveToNext()) {
                    add(DictionaryDirection(cursor.getString(from), cursor.getString(to)))
                }
            }
        }
    }

    fun search(
        query: String,
        source: String?,
        fromLanguageCode: String?,
        toLanguageCode: String?,
        limit: Int = 50,
        offset: Int = 0,
    ): List<DictionaryResult> {
        val folded = SearchNormalizer.normalize(query)
        if (folded.isBlank()) return emptyList()

        val terms = folded.split(" ")
            .map { it.replace(FTS_UNSAFE, "") }
            .filter { it.isNotBlank() }
        if (terms.isEmpty()) return emptyList()
        val match = terms.joinToString(" ") { "$it*" }
        val db = readableDatabase
        return try {
            searchWithFts(db, match, folded, source, fromLanguageCode, toLanguageCode, limit, offset)
        } catch (_: Exception) {
            searchWithLike(db, terms, folded, source, fromLanguageCode, toLanguageCode, limit, offset)
        }
    }

    fun entriesByIds(ids: List<Long>): List<DictionaryResult> {
        if (ids.isEmpty()) return emptyList()
        val placeholders = ids.joinToString(",") { "?" }
        val sql = """
            SELECT id, source, source_ref, word, definition, language_code,
                   from_language_code, to_language_code, pos_title
            FROM entries
            WHERE id IN ($placeholders)
        """.trimIndent()
        val rows = readableDatabase.rawQuery(sql, ids.map { it.toString() }.toTypedArray())
            .use { cursor -> cursor.toResults() }
        val byId = rows.associateBy { it.id }
        return ids.mapNotNull { byId[it] }
    }

    private fun searchWithFts(
        db: SQLiteDatabase,
        match: String,
        folded: String,
        source: String?,
        fromLanguageCode: String?,
        toLanguageCode: String?,
        limit: Int,
        offset: Int,
    ): List<DictionaryResult> {
        val where = StringBuilder("entries_fts MATCH ?")
        val args = arrayListOf(match)
        if (source != null) {
            where.append(" AND e.source = ?")
            args += source
        }
        if (fromLanguageCode != null) {
            where.append(" AND e.from_language_code = ?")
            args += fromLanguageCode
        }
        if (toLanguageCode != null) {
            where.append(" AND e.to_language_code = ?")
            args += toLanguageCode
        }
        args += folded
        args += "$folded%"
        args += limit.toString()
        args += offset.toString()
        val sql = """
            SELECT e.id, e.source, e.word, e.definition, e.language_code,
                   e.from_language_code, e.to_language_code, e.pos_title, e.source_ref
            FROM entries_fts
            CROSS JOIN entries e ON e.id = entries_fts.rowid
            WHERE $where
            ORDER BY CASE
                WHEN e.word_folded = ? THEN 0
                WHEN e.word_folded LIKE ? THEN 1
                ELSE 2
            END, e.word COLLATE NOCASE
            LIMIT ? OFFSET ?
        """.trimIndent()
        return db.rawQuery(sql, args.toTypedArray()).use { cursor -> cursor.toResults() }
    }

    private fun searchWithLike(
        db: SQLiteDatabase,
        terms: List<String>,
        folded: String,
        source: String?,
        fromLanguageCode: String?,
        toLanguageCode: String?,
        limit: Int,
        offset: Int,
    ): List<DictionaryResult> {
        val selection = StringBuilder(terms.joinToString(" AND ") { "word_folded LIKE ?" })
        val args = arrayListOf<String>()
        terms.forEach { args += "%$it%" }
        if (source != null) {
            selection.append(" AND source = ?")
            args += source
        }
        if (fromLanguageCode != null) {
            selection.append(" AND from_language_code = ?")
            args += fromLanguageCode
        }
        if (toLanguageCode != null) {
            selection.append(" AND to_language_code = ?")
            args += toLanguageCode
        }
        args += folded
        args += "$folded%"
        args += limit.toString()
        args += offset.toString()
        val sql = """
            SELECT id, source, source_ref, word, definition, language_code,
                   from_language_code, to_language_code, pos_title
            FROM entries
            WHERE $selection
            ORDER BY CASE
                WHEN word_folded = ? THEN 0
                WHEN word_folded LIKE ? THEN 1
                ELSE 2
            END, word COLLATE NOCASE
            LIMIT ? OFFSET ?
        """.trimIndent()
        return db.rawQuery(sql, args.toTypedArray()).use { cursor -> cursor.toResults() }
    }

    private fun Cursor.toResults(): List<DictionaryResult> {
        val result = ArrayList<DictionaryResult>(count.coerceAtMost(50))
        val id = getColumnIndexOrThrow("id")
        val source = getColumnIndexOrThrow("source")
        val sourceRef = getColumnIndexOrThrow("source_ref")
        val word = getColumnIndexOrThrow("word")
        val definition = getColumnIndexOrThrow("definition")
        val language = getColumnIndexOrThrow("language_code")
        val from = getColumnIndexOrThrow("from_language_code")
        val to = getColumnIndexOrThrow("to_language_code")
        val posTitle = getColumnIndexOrThrow("pos_title")
        while (moveToNext()) {
            result += DictionaryResult(
                id = getLong(id),
                source = getString(source).orEmpty(),
                word = getString(word).orEmpty(),
                definition = getString(definition).orEmpty(),
                languageCode = getString(language),
                fromLanguageCode = getString(from),
                toLanguageCode = getString(to),
                posTitle = getString(posTitle).orEmpty(),
                sourceUrl = sourceUrl(getString(source).orEmpty(), getString(sourceRef).orEmpty()),
            )
        }
        return result
    }

    private fun scalarLong(db: SQLiteDatabase, sql: String): Long = db.rawQuery(sql, null).use { cursor ->
        if (cursor.moveToFirst()) cursor.getLong(0) else 0L
    }

    private fun scalarString(db: SQLiteDatabase, sql: String): String? = db.rawQuery(sql, null).use { cursor ->
        if (cursor.moveToFirst()) cursor.getString(0) else null
    }

    private fun metadataLong(db: SQLiteDatabase, key: String): Long? = db.rawQuery(
        "SELECT value FROM metadata WHERE key = ?",
        arrayOf(key),
    ).use { cursor ->
        if (cursor.moveToFirst()) cursor.getString(0).trim('"').toLongOrNull() else null
    }

    private fun metadataString(db: SQLiteDatabase, key: String): String? = db.rawQuery(
        "SELECT value FROM metadata WHERE key = ?",
        arrayOf(key),
    ).use { cursor ->
        if (cursor.moveToFirst()) cursor.getString(0) else null
    }

    private fun sourceUrl(source: String, sourceRef: String): String = when (source) {
        "tirsik" -> "https://tirsik.net/index.php/ferheng/${Uri.encode(sourceRef)}"
        else -> "https://github.com/Kurdish-Tech/kurdish-tech.github.io"
    }

    private fun copyBundledDatabaseIfPresent() {
        val databaseFile = appContext.getDatabasePath(DATABASE_NAME)
        val markerFile = File("${databaseFile.path}.version")
        val installedVersion = runCatching {
            markerFile.takeIf { it.isFile }?.readText(Charsets.UTF_8)?.trim()
        }.getOrNull()
        if (databaseFile.isFile && installedVersion == BUNDLED_DATABASE_VERSION) return

        val temporaryFile = File("${databaseFile.path}.tmp")
        val markerTemporaryFile = File("${markerFile.path}.tmp")
        val backupFile = File("${databaseFile.path}.bak")
        val walFile = File("${databaseFile.path}-wal")
        val shmFile = File("${databaseFile.path}-shm")
        try {
            temporaryFile.delete()
            appContext.assets.open(DATABASE_ASSET).use { input ->
                databaseFile.parentFile?.mkdirs()
                FileOutputStream(temporaryFile).use { output -> input.copyTo(output) }
            }

            if (databaseFile.exists()) {
                backupFile.delete()
                if (!databaseFile.renameTo(backupFile)) {
                    throw IOException("Could not stage the existing dictionary database")
                }
            }

            walFile.delete()
            shmFile.delete()
            if (!temporaryFile.renameTo(databaseFile)) {
                if (!databaseFile.exists() && backupFile.exists()) backupFile.renameTo(databaseFile)
                throw IOException("Could not install the dictionary database")
            }

            markerTemporaryFile.writeText(BUNDLED_DATABASE_VERSION, Charsets.UTF_8)
            if (!markerTemporaryFile.renameTo(markerFile)) {
                throw IOException("Could not store the dictionary database version")
            }
            backupFile.delete()
        } catch (_: IOException) {
            temporaryFile.delete()
            markerTemporaryFile.delete()
            if (!databaseFile.exists() && backupFile.exists()) backupFile.renameTo(databaseFile)
            // Development builds may intentionally run without the generated asset.
        }
    }

    companion object {
        private const val DATABASE_NAME = "dictionary.db"
        private const val DATABASE_ASSET = "database/dictionary.db"
        private const val DATABASE_VERSION = 2
        private val BUNDLED_DATABASE_VERSION = BuildConfig.DICTIONARY_ASSET_VERSION
        private val FTS_UNSAFE = Regex("[^\\p{L}\\p{N}_]")

        @Volatile
        private var instance: DictionaryDatabase? = null

        fun get(context: Context): DictionaryDatabase = instance ?: synchronized(this) {
            instance ?: DictionaryDatabase(context).also { instance = it }
        }
    }
}
