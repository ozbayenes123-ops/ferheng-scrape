package com.enesozbay.ferheng.ui

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.ColorScheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Shapes
import androidx.compose.material3.Typography
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.Font
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.enesozbay.ferheng.R

val FerhengDisplayFont = FontFamily(
    Font(R.font.fraunces_regular, FontWeight.Normal),
    Font(R.font.fraunces_medium, FontWeight.Medium),
    Font(R.font.fraunces_semibold, FontWeight.SemiBold),
    Font(R.font.fraunces_bold, FontWeight.Bold),
)

val FerhengBodyFont = FontFamily(
    Font(R.font.manrope_regular, FontWeight.Normal),
    Font(R.font.manrope_medium, FontWeight.Medium),
    Font(R.font.manrope_semibold, FontWeight.SemiBold),
    Font(R.font.manrope_bold, FontWeight.Bold),
)

private val PaperLightColors = lightColorScheme(
    primary = Color(0xFF1F5D45),
    onPrimary = Color.White,
    primaryContainer = Color(0xFFD3ECDD),
    onPrimaryContainer = Color(0xFF06281A),
    secondary = Color(0xFF9A6516),
    onSecondary = Color.White,
    secondaryContainer = Color(0xFFF6DFB8),
    onSecondaryContainer = Color(0xFF2E1B00),
    tertiary = Color(0xFF3F5C7A),
    onTertiary = Color.White,
    tertiaryContainer = Color(0xFFD6E4F2),
    onTertiaryContainer = Color(0xFF0A1F33),
    background = Color(0xFFF6F2E8),
    onBackground = Color(0xFF1D1C18),
    surface = Color(0xFFFCF9F1),
    onSurface = Color(0xFF1D1C18),
    surfaceVariant = Color(0xFFECE6D8),
    onSurfaceVariant = Color(0xFF5C584E),
    surfaceContainerLowest = Color(0xFFFFFEFA),
    surfaceContainerLow = Color(0xFFF7F3E9),
    surfaceContainer = Color(0xFFF1ECDF),
    surfaceContainerHigh = Color(0xFFEAE4D6),
    surfaceContainerHighest = Color(0xFFE4DDCE),
    outline = Color(0xFF7D776A),
    outlineVariant = Color(0xFFD2CBBB),
    error = Color(0xFFBA1A1A),
    onError = Color.White,
    errorContainer = Color(0xFFFFDAD6),
    onErrorContainer = Color(0xFF410002),
)

private val InkDarkColors = darkColorScheme(
    primary = Color(0xFF9CCFB3),
    onPrimary = Color(0xFF073826),
    primaryContainer = Color(0xFF1E4D39),
    onPrimaryContainer = Color(0xFFC4ECD6),
    secondary = Color(0xFFE3B672),
    onSecondary = Color(0xFF452B00),
    secondaryContainer = Color(0xFF4A3310),
    onSecondaryContainer = Color(0xFFF6DFB8),
    tertiary = Color(0xFFA9C6E4),
    onTertiary = Color(0xFF102E49),
    tertiaryContainer = Color(0xFF294863),
    onTertiaryContainer = Color(0xFFD6E4F2),
    background = Color(0xFF12130F),
    onBackground = Color(0xFFEAE5D8),
    surface = Color(0xFF1A1C17),
    onSurface = Color(0xFFEAE5D8),
    surfaceVariant = Color(0xFF2A2C25),
    onSurfaceVariant = Color(0xFFB8B2A3),
    surfaceContainerLowest = Color(0xFF0D0E0B),
    surfaceContainerLow = Color(0xFF171914),
    surfaceContainer = Color(0xFF1B1D18),
    surfaceContainerHigh = Color(0xFF262822),
    surfaceContainerHighest = Color(0xFF31332C),
    outline = Color(0xFF8B8577),
    outlineVariant = Color(0xFF3D3C33),
    error = Color(0xFFFFB4AB),
    onError = Color(0xFF690005),
    errorContainer = Color(0xFF93000A),
    onErrorContainer = Color(0xFFFFDAD6),
)

private val FerhengTypography = Typography(
    displaySmall = TextStyle(
        fontFamily = FerhengDisplayFont,
        fontWeight = FontWeight.Bold,
        fontSize = 34.sp,
        lineHeight = 40.sp,
        letterSpacing = (-0.4).sp,
    ),
    headlineSmall = TextStyle(
        fontFamily = FerhengDisplayFont,
        fontWeight = FontWeight.Bold,
        fontSize = 27.sp,
        lineHeight = 32.sp,
        letterSpacing = (-0.2).sp,
    ),
    titleLarge = TextStyle(
        fontFamily = FerhengDisplayFont,
        fontWeight = FontWeight.Bold,
        fontSize = 24.sp,
        lineHeight = 29.sp,
    ),
    titleMedium = TextStyle(
        fontFamily = FerhengDisplayFont,
        fontWeight = FontWeight.SemiBold,
        fontSize = 19.sp,
        lineHeight = 25.sp,
    ),
    titleSmall = TextStyle(
        fontFamily = FerhengDisplayFont,
        fontWeight = FontWeight.SemiBold,
        fontSize = 16.sp,
        lineHeight = 21.sp,
    ),
    bodyLarge = TextStyle(
        fontFamily = FerhengBodyFont,
        fontSize = 16.sp,
        lineHeight = 25.sp,
    ),
    bodyMedium = TextStyle(
        fontFamily = FerhengBodyFont,
        fontSize = 15.sp,
        lineHeight = 23.sp,
    ),
    bodySmall = TextStyle(
        fontFamily = FerhengBodyFont,
        fontSize = 13.sp,
        lineHeight = 19.sp,
    ),
    labelLarge = TextStyle(
        fontFamily = FerhengBodyFont,
        fontWeight = FontWeight.SemiBold,
        fontSize = 13.sp,
        lineHeight = 18.sp,
        letterSpacing = 0.4.sp,
    ),
    labelMedium = TextStyle(
        fontFamily = FerhengBodyFont,
        fontWeight = FontWeight.Medium,
        fontSize = 12.sp,
        lineHeight = 16.sp,
        letterSpacing = 0.5.sp,
    ),
    labelSmall = TextStyle(
        fontFamily = FerhengBodyFont,
        fontWeight = FontWeight.SemiBold,
        fontSize = 11.sp,
        lineHeight = 14.sp,
        letterSpacing = 1.1.sp,
    ),
)

private val FerhengShapes = Shapes(
    extraSmall = RoundedCornerShape(6.dp),
    small = RoundedCornerShape(10.dp),
    medium = RoundedCornerShape(16.dp),
    large = RoundedCornerShape(24.dp),
    extraLarge = RoundedCornerShape(32.dp),
)

@Composable
fun FerhengTheme(content: @Composable () -> Unit) {
    val colors: ColorScheme = if (isSystemInDarkTheme()) InkDarkColors else PaperLightColors
    MaterialTheme(
        colorScheme = colors,
        typography = FerhengTypography,
        shapes = FerhengShapes,
        content = content,
    )
}
