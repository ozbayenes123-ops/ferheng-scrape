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
    ): List<DictionaryResult> = database.search(query, source, fromLanguageCode, toLanguageCode)
}
