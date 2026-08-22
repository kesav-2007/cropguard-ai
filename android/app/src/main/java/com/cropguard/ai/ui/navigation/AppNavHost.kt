package com.cropguard.ai.ui.navigation

import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.navigation.NavHostController
import androidx.navigation.NavType
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.navArgument
import com.cropguard.ai.ui.screens.auth.LoginScreen
import com.cropguard.ai.ui.screens.claims.ClaimDetailsScreen
import com.cropguard.ai.ui.screens.claims.FieldBoundaryScreen
import com.cropguard.ai.ui.screens.farmer.FarmerDashboardScreen
import com.cropguard.ai.ui.screens.farmer.NewClaimScreen
import com.cropguard.ai.ui.screens.ivr.IVRSimulatorScreen
import com.cropguard.ai.ui.screens.officer.OfficerClaimInspectionScreen
import com.cropguard.ai.ui.screens.officer.OfficerDashboardScreen
import com.cropguard.ai.viewmodel.*

@Composable
fun AppNavHost(
    navController: NavHostController,
    authViewModel: AuthViewModel,
    farmerViewModel: FarmerViewModel,
    claimViewModel: ClaimViewModel,
    officerViewModel: OfficerViewModel,
    ivrViewModel: IvrViewModel
) {
    val authToken by authViewModel.authToken.collectAsState()
    val userRole by authViewModel.userRole.collectAsState()

    val startDestination = when {
        authToken.isNullOrEmpty() -> Screen.Login.route
        userRole == "OFFICER" -> Screen.OfficerDashboard.route
        else -> Screen.FarmerDashboard.route
    }

    NavHost(navController = navController, startDestination = startDestination) {
        composable(Screen.Login.route) {
            LoginScreen(
                viewModel = authViewModel,
                onLoginSuccess = { role ->
                    if (role == "OFFICER") {
                        navController.navigate(Screen.OfficerDashboard.route) {
                            popUpTo(Screen.Login.route) { inclusive = true }
                        }
                    } else {
                        navController.navigate(Screen.FarmerDashboard.route) {
                            popUpTo(Screen.Login.route) { inclusive = true }
                        }
                    }
                }
            )
        }

        composable(Screen.FarmerDashboard.route) {
            FarmerDashboardScreen(
                authViewModel = authViewModel,
                farmerViewModel = farmerViewModel,
                onNavigateToClaimDetails = { claimId -> navController.navigate(Screen.ClaimDetails.createRoute(claimId)) },
                onNavigateToNewClaim = { navController.navigate(Screen.NewClaim.route) },
                onNavigateToFieldBoundary = { claimId -> navController.navigate(Screen.FieldBoundary.createRoute(claimId)) },
                onNavigateToIVR = { navController.navigate(Screen.IVRSimulator.route) },
                onLogout = {
                    authViewModel.logout()
                    navController.navigate(Screen.Login.route) { popUpTo(0) }
                }
            )
        }

        composable(Screen.OfficerDashboard.route) {
            OfficerDashboardScreen(
                officerViewModel = officerViewModel,
                ivrViewModel = ivrViewModel,
                onNavigateToInspection = { claimId -> navController.navigate(Screen.OfficerInspection.createRoute(claimId)) },
                onLogout = {
                    authViewModel.logout()
                    navController.navigate(Screen.Login.route) { popUpTo(0) }
                }
            )
        }

        composable(
            route = Screen.ClaimDetails.route,
            arguments = listOf(navArgument("claimId") { type = NavType.StringType })
        ) { backStackEntry ->
            val claimId = backStackEntry.arguments?.getString("claimId") ?: "CLM-2026-000003"
            ClaimDetailsScreen(
                claimId = claimId,
                claimViewModel = claimViewModel,
                ivrViewModel = ivrViewModel,
                onNavigateBack = { navController.popBackStack() },
                onNavigateToFieldBoundary = { id -> navController.navigate(Screen.FieldBoundary.createRoute(id)) }
            )
        }

        composable(
            route = Screen.OfficerInspection.route,
            arguments = listOf(navArgument("claimId") { type = NavType.StringType })
        ) { backStackEntry ->
            val claimId = backStackEntry.arguments?.getString("claimId") ?: "CLM-2026-000003"
            OfficerClaimInspectionScreen(
                claimId = claimId,
                claimViewModel = claimViewModel,
                officerViewModel = officerViewModel,
                ivrViewModel = ivrViewModel,
                onNavigateBack = { navController.popBackStack() },
                onNavigateToFieldBoundary = { id -> navController.navigate(Screen.FieldBoundary.createRoute(id)) }
            )
        }

        composable(Screen.NewClaim.route) {
            NewClaimScreen(
                authViewModel = authViewModel,
                claimViewModel = claimViewModel,
                onNavigateBack = { navController.popBackStack() },
                onClaimCreated = { claimId ->
                    navController.navigate(Screen.ClaimDetails.createRoute(claimId)) {
                        popUpTo(Screen.FarmerDashboard.route)
                    }
                }
            )
        }

        composable(
            route = Screen.FieldBoundary.route,
            arguments = listOf(navArgument("claimId") { type = NavType.StringType })
        ) { backStackEntry ->
            val claimId = backStackEntry.arguments?.getString("claimId") ?: "CLM-2026-000003"
            FieldBoundaryScreen(
                claimId = claimId,
                claimViewModel = claimViewModel,
                onNavigateBack = { navController.popBackStack() }
            )
        }

        composable(Screen.IVRSimulator.route) {
            IVRSimulatorScreen(
                ivrViewModel = ivrViewModel,
                onNavigateBack = { navController.popBackStack() }
            )
        }
    }
}
