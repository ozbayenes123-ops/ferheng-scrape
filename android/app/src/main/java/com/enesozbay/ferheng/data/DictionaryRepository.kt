package com.enesozbay.ferheng.data

import android.content.Context

class DictionaryRepository(context: Context) {
    private val appContext = context.applicationContext
    private val database by lazy(LazyThreadSafetyMode.SYNCHRONIZED) {
        DictionaryDatabase.get(appContext)
    }

    fun status(): DictionaryStatus = database.status()

    fun availableDirections(): List<DictionaryDirection> = database.availableDirections()

    fun search(
        query: String,
        source: String?,
        fromLanguageCode: String?,
        toLanguageCode: String?,
        limit: Int = 50,
        offset: Int = 0,
    ): List<DictionaryResult> = database.search(query, source, fromLanguageCode, toLanguageCode, limit, offset)

    fun favorites(ids: List<Long>): List<DictionaryResult> = database.entriesByIds(ids)
}
