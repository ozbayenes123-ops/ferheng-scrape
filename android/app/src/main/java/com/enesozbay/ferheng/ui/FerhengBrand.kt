package com.enesozbay.ferheng.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Icon
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.unit.Dp
import com.enesozbay.ferheng.R

private val BrandInk = Color(0xFF0C3A29)
private val BrandTeal = Color(0xFF1A6A50)
private val BrandCream = Color(0xFFFFF3DC)
private val BrandAmber = Color(0xFFF2B65A)

/** Modern F monogram tile; matches the adaptive launcher icon. */
@Composable
fun BrandMark(size: Dp, modifier: Modifier = Modifier) {
    Box(
        modifier = modifier
            .size(size)
            .clip(RoundedCornerShape(size * 0.30f))
            .background(Brush.linearGradient(listOf(BrandInk, BrandTeal))),
        contentAlignment = Alignment.Center,
    ) {
        Icon(
            painter = painterResource(R.drawable.ic_brand_f_core),
            contentDescription = null,
            tint = BrandCream,
            modifier = Modifier.fillMaxSize(),
        )
        Icon(
            painter = painterResource(R.drawable.ic_brand_f_mid),
            contentDescription = null,
            tint = BrandAmber,
            modifier = Modifier.fillMaxSize(),
        )
    }
}
