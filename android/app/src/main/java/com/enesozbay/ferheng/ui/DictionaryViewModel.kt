package com.enesozbay.ferheng.ui

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.enesozbay.ferheng.data.DictionaryDirection
import com.enesozbay.ferheng.data.DictionaryRepository
import com.enesozbay.ferheng.data.DictionaryResult
import com.enesozbay.ferheng.data.DictionaryStatus
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.FlowPreview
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
    val status: DictionaryStatus = DictionaryStatus(false, 0, 0, ""),
    val isInitializing: Boolean = true,
    val isLoading: Boolean = false,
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
    private val query = MutableStateFlow("")
    private val source = MutableStateFlow<String?>(null)
    private val direction = MutableStateFlow<DirectionFilter?>(null)
    private val retryToken = MutableStateFlow(0)
    private val _state = MutableStateFlow(DictionaryUiState())
    val state: StateFlow<DictionaryUiState> = _state.asStateFlow()

    init {
        loadStatus()
        viewModelScope.launch {
            combine(query, source, direction, retryToken) { text, selectedSource, selectedDirection, _ ->
                SearchInput(text, selectedSource, selectedDirection)
            }
                .debounce(180)
                .collectLatest { input ->
                    _state.update {
                        it.copy(
                            source = input.source,
                            direction = input.direction,
                            results = if (input.text.isBlank()) emptyList() else it.results,
                            isLoading = input.text.isNotBlank(),
                            error = if (input.text.isNotBlank() || it.status.hasData) null else it.error,
                        )
                    }
                    if (input.text.isBlank()) {
                        _state.update { it.copy(isLoading = false) }
                        return@collectLatest
                    }

                    try {
                        val results = withContext(Dispatchers.IO) {
                            repository.search(
                                input.text,
                                input.source,
                                input.direction?.from,
                                input.direction?.to,
                            )
                        }
                        _state.update {
                            it.copy(
                                results = results,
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
                _state.update {
                    it.copy(
                        status = status,
                        directions = directions,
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
    }

    fun selectDirection(value: DirectionFilter?) {
        direction.value = value
    }

    fun retry() {
        loadStatus()
        retryToken.update { it + 1 }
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
