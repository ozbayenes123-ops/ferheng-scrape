package com.enesozbay.ferheng

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.activity.viewModels
import com.enesozbay.ferheng.ui.DictionaryScreen
import com.enesozbay.ferheng.ui.DictionaryViewModel
import com.enesozbay.ferheng.ui.FerhengTheme

class MainActivity : ComponentActivity() {
    private val viewModel by viewModels<DictionaryViewModel>()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent {
            FerhengTheme {
                DictionaryScreen(viewModel)
            }
        }
    }
}
