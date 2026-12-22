package com.enesozbay.ferheng.ui

import android.widget.Toast
import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.animateContentSize
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.defaultMinSize
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Bookmark
import androidx.compose.material.icons.filled.BookmarkBorder
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalClipboardManager
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalUriHandler
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.enesozbay.ferheng.R
import com.enesozbay.ferheng.data.DictionaryResult

@Composable
fun EntryList(
    results: List<DictionaryResult>,
    favorites: List<Long>,
    hasMore: Boolean,
    isLoadingMore: Boolean,
    onToggleFavorite: (Long) -> Unit,
    onLoadMore: () -> Unit,
) {
    LazyColumn(
        modifier = Modifier.fillMaxSize(),
        contentPadding = PaddingValues(bottom = 28.dp),
    ) {
        item {
            Text(
                text = if (hasMore) {
                    stringResource(R.string.results_count_more, results.size)
                } else {
                    stringResource(R.string.results_count, results.size)
                },
                style = MaterialTheme.typography.labelSmall.copy(letterSpacing = 1.2.sp),
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.padding(top = 8.dp, bottom = 2.dp),
            )
        }
        items(results, key = { it.id }) { result ->
            DictionaryEntry(
                result = result,
                isFavorite = result.id in favorites,
                onToggleFavorite = onToggleFavorite,
                modifier = Modifier.animateItem(),
            )
        }
        if (hasMore) {
            item {
                LoadMoreRow(isLoadingMore = isLoadingMore, onLoadMore = onLoadMore)
            }
        }
    }
}

@Composable
private fun DictionaryEntry(
    result: DictionaryResult,
    isFavorite: Boolean,
    onToggleFavorite: (Long) -> Unit,
    modifier: Modifier = Modifier,
) {
    var expanded by remember(result.id) { mutableStateOf(false) }
    val uriHandler = LocalUriHandler.current
    val clipboard = LocalClipboardManager.current
    val context = LocalContext.current
    val bookmarkTint by animateColorAsState(
        targetValue = if (isFavorite) {
            MaterialTheme.colorScheme.secondary
        } else {
            MaterialTheme.colorScheme.onSurfaceVariant
        },
        label = "bookmarkTint",
    )
    val definition = result.definition.ifBlank { stringResource(R.string.definition_missing) }
    val definitionLines = remember(result.id, result.definition) {
        result.definition.split('\n').map { it.trim() }.filter { it.isNotEmpty() }
    }
    val alreadyNumbered = remember(definitionLines) {
        definitionLines.any { line -> Regex("^\\d+[.)]").containsMatchIn(line) }
    }
    val numberedList = definitionLines.size > 1 && !alreadyNumbered
    val collapseLimit = 4
    val canExpand = if (definitionLines.size > 1) {
        definitionLines.size > collapseLimit
    } else {
        result.definition.length > 170
    }
    val direction = listOfNotNull(result.fromLanguageCode, result.toLanguageCode)
        .joinToString(" → ") { languageName(it) }
    val sourceLabel = if (result.source == "tirsik") {
        stringResource(R.string.source_tirsik)
    } else {
        stringResource(R.string.source_wikiferheng)
    }

    Column(modifier = modifier.fillMaxWidth()) {
        Column(
            modifier = Modifier
                .fillMaxWidth()
                .padding(top = 13.dp, bottom = 10.dp),
        ) {
            Row(modifier = Modifier.fillMaxWidth(), verticalAlignment = Alignment.Top) {
                Column(modifier = Modifier.weight(1f)) {
                    Text(
                        text = result.word,
                        style = MaterialTheme.typography.titleLarge,
                        color = MaterialTheme.colorScheme.onSurface,
                    )
                    Spacer(Modifier.height(4.dp))
                    Row(
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(8.dp),
                    ) {
                        if (result.posTitle.isNotBlank()) {
                            PosBadge(result.posTitle)
                        }
                        Text(
                            text = sourceLabel.uppercase(),
                            style = MaterialTheme.typography.labelSmall.copy(letterSpacing = 1.1.sp),
                            color = if (result.source == "tirsik") {
                                MaterialTheme.colorScheme.tertiary
                            } else {
                                MaterialTheme.colorScheme.primary
                            },
                        )
                    }
                }
                IconButton(
                    onClick = { onToggleFavorite(result.id) },
                    modifier = Modifier.size(40.dp),
                ) {
                    Icon(
                        imageVector = if (isFavorite) Icons.Default.Bookmark else Icons.Default.BookmarkBorder,
                        contentDescription = stringResource(
                            if (isFavorite) R.string.remove_favorite else R.string.add_favorite,
                        ),
                        tint = bookmarkTint,
                        modifier = Modifier.size(21.dp),
                    )
                }
            }
            Spacer(Modifier.height(5.dp))
            if (definitionLines.size > 1) {
                val visibleLines = if (expanded) definitionLines else definitionLines.take(collapseLimit)
                Column(
                    modifier = Modifier.animateContentSize(),
                    verticalArrangement = Arrangement.spacedBy(3.dp),
                ) {
                    visibleLines.forEachIndexed { index, line ->
                        Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                            if (numberedList) {
                                Text(
                                    text = "${index + 1}.",
                                    style = MaterialTheme.typography.labelMedium,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                                    modifier = Modifier.width(16.dp),
                                )
                            }
                            Text(
                                text = line,
                                style = MaterialTheme.typography.bodyMedium,
                                color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.92f),
                                lineHeight = 23.sp,
                            )
                        }
                    }
                }
            } else {
                Text(
                    text = definition,
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.92f),
                    maxLines = if (expanded) Int.MAX_VALUE else 4,
                    overflow = TextOverflow.Ellipsis,
                    lineHeight = 23.sp,
                    modifier = Modifier.animateContentSize(),
                )
            }
            if (canExpand) {
                Text(
                    text = stringResource(if (expanded) R.string.show_less else R.string.read_more),
                    style = MaterialTheme.typography.labelMedium,
                    color = MaterialTheme.colorScheme.secondary,
                    modifier = Modifier
                        .clickable { expanded = !expanded }
                        .padding(top = 7.dp, bottom = 1.dp, end = 12.dp),
                )
            }
            Spacer(Modifier.height(2.dp))
            Row(
                modifier = Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Text(
                    text = direction,
                    style = MaterialTheme.typography.labelSmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                    modifier = Modifier.weight(1f),
                )
                EntryAction(
                    text = stringResource(R.string.copy),
                    onClick = {
                        clipboard.setText(AnnotatedString("${result.word}: ${result.definition}"))
                        Toast.makeText(context, R.string.copied, Toast.LENGTH_SHORT).show()
                    },
                )
                Spacer(Modifier.width(10.dp))
                EntryAction(
                    text = stringResource(R.string.open_source),
                    onClick = { runCatching { uriHandler.openUri(result.sourceUrl) } },
                )
            }
        }
        HorizontalDivider(color = MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.65f))
    }
}

@Composable
private fun PosBadge(title: String) {
    Surface(
        shape = RoundedCornerShape(6.dp),
        color = MaterialTheme.colorScheme.secondaryContainer.copy(alpha = 0.8f),
        contentColor = MaterialTheme.colorScheme.onSecondaryContainer,
    ) {
        Text(
            text = title,
            style = MaterialTheme.typography.labelSmall.copy(
                letterSpacing = 0.5.sp,
                fontWeight = FontWeight.SemiBold,
            ),
            modifier = Modifier.padding(horizontal = 6.dp, vertical = 2.dp),
        )
    }
}

@Composable
private fun EntryAction(text: String, onClick: () -> Unit) {
    Text(
        text = text.uppercase(),
        style = MaterialTheme.typography.labelSmall.copy(letterSpacing = 1.1.sp),
        color = MaterialTheme.colorScheme.onSurfaceVariant,
        modifier = Modifier
            .defaultMinSize(minHeight = 36.dp)
            .clickable(onClick = onClick)
            .padding(horizontal = 4.dp, vertical = 8.dp),
    )
}

@Composable
private fun LoadMoreRow(isLoadingMore: Boolean, onLoadMore: () -> Unit) {
    Box(
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = 20.dp),
        contentAlignment = Alignment.Center,
    ) {
        if (isLoadingMore) {
            Row(
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                CircularProgressIndicator(
                    modifier = Modifier.size(14.dp),
                    strokeWidth = 2.dp,
                    color = MaterialTheme.colorScheme.primary,
                )
                Text(
                    text = stringResource(R.string.loading_more),
                    style = MaterialTheme.typography.labelMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        } else {
            OutlinedButton(
                onClick = onLoadMore,
                shape = RoundedCornerShape(50),
                border = BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant),
                contentPadding = PaddingValues(horizontal = 20.dp, vertical = 10.dp),
            ) {
                Text(
                    text = stringResource(R.string.load_more),
                    style = MaterialTheme.typography.labelLarge,
                    fontWeight = FontWeight.Medium,
                )
            }
        }
    }
}
