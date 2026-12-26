package com.enesozbay.ferheng.data

import android.content.Context
import org.json.JSONArray

/** Local-only search history and favorites; nothing leaves the device. */
class UserDataStore(context: Context) {
    private val prefs = context.applicationContext.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)

    fun history(): List<String> = readList(KEY_HISTORY)

    fun favorites(): List<Long> = readList(KEY_FAVORITES).mapNotNull { it.toLongOrNull() }

    fun addHistory(query: String): List<String> {
        val updated = mergeHistory(history(), query)
        writeList(KEY_HISTORY, updated)
        return updated
    }

    fun clearHistory(): List<String> {
        writeList(KEY_HISTORY, emptyList())
        return emptyList()
    }

    fun saveFavorites(ids: List<Long>) {
        writeList(KEY_FAVORITES, ids.map { it.toString() })
    }

    fun language(): String = prefs.getString(KEY_LANGUAGE, DEFAULT_LANGUAGE) ?: DEFAULT_LANGUAGE

    fun saveLanguage(code: String) {
        prefs.edit().putString(KEY_LANGUAGE, code).apply()
    }

    private fun readList(key: String): List<String> {
        val raw = prefs.getString(key, null) ?: return emptyList()
        return runCatching {
            val array = JSONArray(raw)
            buildList { for (index in 0 until array.length()) add(array.getString(index)) }
        }.getOrDefault(emptyList())
    }

    private fun writeList(key: String, values: List<String>) {
        prefs.edit().putString(key, JSONArray(values).toString()).apply()
    }

    companion object {
        private const val PREFS_NAME = "ferheng_user_data"
        private const val KEY_HISTORY = "search_history"
        private const val KEY_FAVORITES = "favorite_ids"
        private const val KEY_LANGUAGE = "ui_language"
        const val DEFAULT_LANGUAGE = "tr"
        const val MAX_HISTORY = 10

        fun languageTag(context: Context): String {
            val prefs = context.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
            return prefs.getString(KEY_LANGUAGE, DEFAULT_LANGUAGE) ?: DEFAULT_LANGUAGE
        }

        /** Keeps history compact while the user refines a query (typing "roj" after "ro"). */
        internal fun mergeHistory(current: List<String>, query: String): List<String> {
            val normalized = query.trim().replace(Regex("\\s+"), " ")
            if (normalized.isEmpty()) return current
            val head = current.firstOrNull()
            val updated = when {
                head == null -> listOf(normalized)
                head == normalized -> current
                head.startsWith(normalized) -> current
                normalized.startsWith(head) -> listOf(normalized) + current.drop(1)
                else -> listOf(normalized) + current.filterNot { it == normalized }
            }
            return updated.take(MAX_HISTORY)
        }
    }
}
