package com.enesozbay.ferheng.data

import org.junit.Assert.assertEquals
import org.junit.Test

class SearchNormalizerTest {
    @Test
    fun matches_pipeline_arabic_and_latin_folding() {
        assertEquals("جلطه ياسي ss", SearchNormalizer.normalize("جلطة ياسى ß"))
    }

    @Test
    fun removes_diacritics_and_collapses_spaces() {
        assertEquals("sev u roj", SearchNormalizer.normalize("  Şev û   Roj  "))
    }

    @Test
    fun folds_turkish_and_kurdish_letters_to_ascii() {
        assertEquals("istanbul", SearchNormalizer.normalize("İstanbul"))
        assertEquals("ce u", SearchNormalizer.normalize("Çê û"))
    }

    @Test
    fun folds_arabic_script_variants() {
        assertEquals("كتاب", SearchNormalizer.normalize("کتاب"))
        assertEquals("", SearchNormalizer.normalize("   "))
    }
}
