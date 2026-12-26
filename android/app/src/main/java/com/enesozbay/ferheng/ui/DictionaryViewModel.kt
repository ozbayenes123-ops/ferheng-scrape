package com.enesozbay.ferheng.ui

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.enesozbay.ferheng.data.DictionaryDirection
import com.enesozbay.ferheng.data.DictionaryRepository
import com.enesozbay.ferheng.data.DictionaryResult
import com.enesozbay.ferheng.data.DictionaryStatus
import com.enesozbay.ferheng.data.UserDataStore
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.FlowPreview
import kotlinx.coroutines.Job
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.collectLatest
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.debounce
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

data class DictionaryUiState(
    val query: String = "",
    val source: String? = null,
    val direction: DirectionFilter? = null,
    val directions: List<DirectionFilter> = emptyList(),
    val results: List<DictionaryResult> = emptyList(),
    val history: List<String> = emptyList(),
    val favorites: List<Long> = emptyList(),
    val favoriteResults: List<DictionaryResult> = emptyList(),
    val language: String = UserDataStore.DEFAULT_LANGUAGE,
    val status: DictionaryStatus = DictionaryStatus(false, 0, 0, ""),
    val isInitializing: Boolean = true,
    val isLoading: Boolean = false,
    val isLoadingMore: Boolean = false,
    val hasMore: Boolean = false,
    val error: DictionaryError? = null,
)

enum class DictionaryError {
    DATABASE,
    SEARCH,
}

data class DirectionFilter(
    val from: String,
    val to: String,
    val label: String,
)

@OptIn(FlowPreview::class)
class DictionaryViewModel(application: Application) : AndroidViewModel(application) {
    private val repository = DictionaryRepository(application)
    private val userData = UserDataStore(application)
    private val query = MutableStateFlow("")
    private val source = MutableStateFlow<String?>(null)
    private val direction = MutableStateFlow<DirectionFilter?>(null)
    private val retryToken = MutableStateFlow(0)
    private val _state = MutableStateFlow(DictionaryUiState())
    val state: StateFlow<DictionaryUiState> = _state.asStateFlow()
    private var loadMoreJob: Job? = null

    init {
        loadStatus()
        viewModelScope.launch {
            combine(query, source, direction, retryToken) { text, selectedSource, selectedDirection, _ ->
                SearchInput(text, selectedSource, selectedDirection)
            }
                .debounce(120)
                .collectLatest { input ->
                    loadMoreJob?.cancel()
                    _state.update {
                        it.copy(
                            source = input.source,
                            direction = input.direction,
                            results = if (input.text.isBlank()) emptyList() else it.results,
                            hasMore = if (input.text.isBlank()) false else it.hasMore,
                            isLoading = input.text.isNotBlank(),
                            isLoadingMore = false,
                            error = if (input.text.isNotBlank() || it.status.hasData) null else it.error,
                        )
                    }
                    if (input.text.isBlank()) {
                        _state.update { it.copy(isLoading = false, hasMore = false) }
                        return@collectLatest
                    }

                    try {
                        val (page, history) = withContext(Dispatchers.IO) {
                            val rows = repository.search(
                                input.text,
                                input.source,
                                input.direction?.from,
                                input.direction?.to,
                                PAGE_SIZE + 1,
                                0,
                            )
                            val history = userData.addHistory(input.text)
                            rows to history
                        }
                        _state.update {
                            it.copy(
                                results = page.take(PAGE_SIZE),
                                history = history,
                                hasMore = page.size > PAGE_SIZE,
                                isLoading = false,
                                error = null,
                            )
                        }
                    } catch (cancelled: CancellationException) {
                        throw cancelled
                    } catch (_: Exception) {
                        _state.update {
                            it.copy(
                                results = emptyList(),
                                hasMore = false,
                                isLoading = false,
                                error = DictionaryError.SEARCH,
                            )
                        }
                    }
                }
        }
    }

    private fun loadStatus() {
        _state.update { it.copy(isInitializing = true, error = null) }
        viewModelScope.launch(Dispatchers.IO) {
            try {
                val status = repository.status()
                val directions = repository.availableDirections().map(::toDirectionFilter)
                val history = userData.history()
                val favorites = userData.favorites()
                val language = userData.language()
                _state.update {
                    it.copy(
                        status = status,
                        directions = directions,
                        history = history,
                        favorites = favorites,
                        language = language,
                        isInitializing = false,
                    )
                }
            } catch (cancelled: CancellationException) {
                throw cancelled
            } catch (_: Exception) {
                _state.update {
                    it.copy(
                        isInitializing = false,
                        error = DictionaryError.DATABASE,
                    )
                }
            }
        }
    }

    fun updateQuery(value: String) {
        val newValue = value.take(MAX_QUERY_LENGTH)
        query.value = newValue
        _state.update { it.copy(query = newValue) }
    }

    fun selectSource(value: String?) {
        if (value == "kurdish-tech") direction.value = null
        source.value = value
        _state.update {
            it.copy(
                source = value,
                direction = if (value == "kurdish-tech") null else it.direction,
            )
        }
    }

    fun selectDirection(value: DirectionFilter?) {
        direction.value = value
        _state.update { it.copy(direction = value) }
    }

    fun clearFilters() {
        source.value = null
        direction.value = null
        _state.update { it.copy(source = null, direction = null) }
    }

    fun loadMore() {
        val snapshot = _state.value
        if (snapshot.isLoading || snapshot.isLoadingMore || !snapshot.hasMore || snapshot.query.isBlank()) {
            return
        }
        val input = SearchInput(snapshot.query, snapshot.source, snapshot.direction)
        _state.update { it.copy(isLoadingMore = true) }
        loadMoreJob?.cancel()
        loadMoreJob = viewModelScope.launch {
            try {
                val page = withContext(Dispatchers.IO) {
                    repository.search(
                        input.text,
                        input.source,
                        input.direction?.from,
                        input.direction?.to,
                        PAGE_SIZE + 1,
                        snapshot.results.size,
                    )
                }
                val next = page.take(PAGE_SIZE)
                _state.update { current ->
                    if (current.query != input.text ||
                        current.source != input.source ||
                        current.direction != input.direction
                    ) {
                        current
                    } else {
                        current.copy(
                            results = (current.results + next).distinctBy { it.id },
                            hasMore = page.size > PAGE_SIZE,
                            isLoadingMore = false,
                        )
                    }
                }
            } catch (cancelled: CancellationException) {
                throw cancelled
            } catch (_: Exception) {
                _state.update { it.copy(isLoadingMore = false) }
            }
        }
    }

    fun retry() {
        loadStatus()
        retryToken.update { it + 1 }
    }

    fun setLanguage(code: String) {
        if (code != "tr" && code != "ku") return
        userData.saveLanguage(code)
        _state.update { it.copy(language = code) }
    }

    fun clearHistory() {
        _state.update { it.copy(history = userData.clearHistory()) }
    }

    fun toggleFavorite(id: Long) {
        val current = _state.value.favorites.toMutableList()
        if (!current.remove(id)) current.add(0, id)
        val favorites = current.toList()
        _state.update { state ->
            state.copy(
                favorites = favorites,
                favoriteResults = if (id in favorites) {
                    state.favoriteResults
                } else {
                    state.favoriteResults.filterNot { it.id == id }
                },
            )
        }
        viewModelScope.launch(Dispatchers.IO) { userData.saveFavorites(favorites) }
    }

    fun refreshFavorites() {
        viewModelScope.launch(Dispatchers.IO) {
            val ids = userData.favorites()
            val results = runCatching { repository.favorites(ids) }.getOrDefault(emptyList())
            _state.update { it.copy(favorites = ids, favoriteResults = results) }
        }
    }

    private fun toDirectionFilter(direction: DictionaryDirection): DirectionFilter = DirectionFilter(
        from = direction.from,
        to = direction.to,
        label = "${languageName(direction.from)} → ${languageName(direction.to)}",
    )

    private data class SearchInput(
        val text: String,
        val source: String?,
        val direction: DirectionFilter?,
    )

    private companion object {
        const val MAX_QUERY_LENGTH = 120
        const val PAGE_SIZE = 50
    }
}

internal fun languageName(code: String): String = when (code) {
    "ku" -> "Kurmancî"
    "zza" -> "Zazakî"
    "sor" -> "Soranî"
    "tr" -> "Türkçe"
    "en" -> "English"
    "de" -> "Deutsch"
    "ru" -> "Русский"
    "ko" -> "한국어"
    "eo" -> "Esperanto"
    else -> code
}
