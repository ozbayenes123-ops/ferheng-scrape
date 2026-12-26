package com.enesozbay.ferheng

import android.content.Context
import android.content.res.Configuration
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.activity.viewModels
import com.enesozbay.ferheng.data.UserDataStore
import com.enesozbay.ferheng.ui.DictionaryViewModel
import com.enesozbay.ferheng.ui.FerhengScreen
import com.enesozbay.ferheng.ui.FerhengTheme
import java.util.Locale

class MainActivity : ComponentActivity() {
    private val viewModel by viewModels<DictionaryViewModel>()

    override fun attachBaseContext(newBase: Context) {
        val locale = Locale.forLanguageTag(UserDataStore.languageTag(newBase))
        val configuration = Configuration(newBase.resources.configuration)
        configuration.setLocale(locale)
        super.attachBaseContext(newBase.createConfigurationContext(configuration))
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent {
            FerhengTheme {
                FerhengScreen(
                    viewModel = viewModel,
                    onLanguageChanged = { recreate() },
                )
            }
        }
    }
}
