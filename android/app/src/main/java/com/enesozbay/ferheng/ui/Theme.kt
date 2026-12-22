package com.enesozbay.ferheng.ui

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ColorScheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color

private val FerhengLightColors = lightColorScheme(
    primary = Color(0xFF1C6048),
    onPrimary = Color.White,
    primaryContainer = Color(0xFFBCEFD8),
    onPrimaryContainer = Color(0xFF002115),
    secondary = Color(0xFF80541B),
    onSecondary = Color.White,
    secondaryContainer = Color(0xFFFFDDB3),
    onSecondaryContainer = Color(0xFF2B1700),
    tertiary = Color(0xFF4B5C91),
    onTertiary = Color.White,
    tertiaryContainer = Color(0xFFDBE1FF),
    onTertiaryContainer = Color(0xFF051A4B),
    background = Color(0xFFF8FAF7),
    onBackground = Color(0xFF191C1A),
    surface = Color(0xFFF8FAF7),
    onSurface = Color(0xFF191C1A),
    surfaceVariant = Color(0xFFDCE5DE),
    onSurfaceVariant = Color(0xFF404943),
    surfaceContainerLowest = Color.White,
    surfaceContainerLow = Color(0xFFF2F5F1),
    surfaceContainer = Color(0xFFECF0EB),
    surfaceContainerHigh = Color(0xFFE6EAE5),
    surfaceContainerHighest = Color(0xFFE0E5DF),
    outline = Color(0xFF717973),
    outlineVariant = Color(0xFFC0C9C1),
)

private val FerhengDarkColors = darkColorScheme(
    primary = Color(0xFFA1D4B9),
    onPrimary = Color(0xFF003824),
    primaryContainer = Color(0xFF005235),
    onPrimaryContainer = Color(0xFFBCEFD8),
    secondary = Color(0xFFF2BD75),
    onSecondary = Color(0xFF452B00),
    secondaryContainer = Color(0xFF624000),
    onSecondaryContainer = Color(0xFFFFDDB3),
    tertiary = Color(0xFFBBC5F5),
    onTertiary = Color(0xFF1D2D60),
    tertiaryContainer = Color(0xFF344482),
    onTertiaryContainer = Color(0xFFDBE1FF),
    background = Color(0xFF101412),
    onBackground = Color(0xFFE1E3E0),
    surface = Color(0xFF101412),
    onSurface = Color(0xFFE1E3E0),
    surfaceVariant = Color(0xFF404943),
    onSurfaceVariant = Color(0xFFC0C9C1),
    surfaceContainerLowest = Color(0xFF0B0F0D),
    surfaceContainerLow = Color(0xFF181C1A),
    surfaceContainer = Color(0xFF1C201D),
    surfaceContainerHigh = Color(0xFF262B27),
    surfaceContainerHighest = Color(0xFF303532),
    outline = Color(0xFF8A938C),
    outlineVariant = Color(0xFF404943),
)

@Composable
fun FerhengTheme(content: @Composable () -> Unit) {
    val colors: ColorScheme = if (isSystemInDarkTheme()) FerhengDarkColors else FerhengLightColors
    MaterialTheme(colorScheme = colors, content = content)
}
