package com.enesozbay.ferheng.data

import org.junit.Assert.assertEquals
import org.junit.Test

class UserDataStoreTest {
    @Test
    fun refines_head_instead_of_duplicating_prefixes() {
        assertEquals(listOf("ro"), UserDataStore.mergeHistory(emptyList(), "ro"))
        assertEquals(listOf("roj"), UserDataStore.mergeHistory(listOf("ro"), "roj"))
        assertEquals(listOf("roj"), UserDataStore.mergeHistory(listOf("roj"), "ro"))
    }

    @Test
    fun moves_existing_query_to_front_and_caps_history() {
        assertEquals(listOf("sev", "roj"), UserDataStore.mergeHistory(listOf("roj", "sev"), "sev"))

        val full = (1..12).map { "q$it" }
        val merged = UserDataStore.mergeHistory(full, "new")
        assertEquals(UserDataStore.MAX_HISTORY, merged.size)
        assertEquals("new", merged.first())
        assertEquals("q9", merged.last())
    }

    @Test
    fun ignores_blank_input_and_trims_whitespace() {
        assertEquals(listOf("roj"), UserDataStore.mergeHistory(listOf("roj"), "   "))
        assertEquals(listOf("roj ba"), UserDataStore.mergeHistory(emptyList(), "  roj   ba  "))
    }
}
