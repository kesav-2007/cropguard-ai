package com.cropguard.ai

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.ui.Modifier
import androidx.navigation.compose.rememberNavController
import com.cropguard.ai.data.api.ApiClient
import com.cropguard.ai.data.repository.*
import com.cropguard.ai.ui.navigation.AppNavHost
import com.cropguard.ai.ui.theme.CropGaurdAITheme
import com.cropguard.ai.viewmodel.*

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate()

        val app = application as CropGuardApp
        val userPrefs = app.userPreferences
        val apiService = ApiClient.apiService

        val authRepository = AuthRepository(apiService, userPrefs)
        val farmerRepository = FarmerRepository(apiService)
        val claimRepository = ClaimRepository(apiService)
        val ivrRepository = IvrRepository(apiService)

        val authViewModel = AuthViewModel(authRepository, userPrefs)
        val farmerViewModel = FarmerViewModel(farmerRepository, claimRepository)
        val claimViewModel = ClaimViewModel(claimRepository)
        val officerViewModel = OfficerViewModel(claimRepository)
        val ivrViewModel = IvrViewModel(ivrRepository)

        setContent {
            CropGaurdAITheme {
                Surface(
                    modifier = Modifier.fillMaxSize(),
                    color = MaterialTheme.colorScheme.background
                ) {
                    val navController = rememberNavController()
                    AppNavHost(
                        navController = navController,
                        authViewModel = authViewModel,
                        farmerViewModel = farmerViewModel,
                        claimViewModel = claimViewModel,
                        officerViewModel = officerViewModel,
                        ivrViewModel = ivrViewModel
                    )
                }
            }
        }
    }
}
