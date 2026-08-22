package com.cropguard.ai.ui.navigation

sealed class Screen(val route: String) {
    object Login : Screen("login")
    object FarmerDashboard : Screen("farmer_dashboard")
    object OfficerDashboard : Screen("officer_dashboard")
    object ClaimDetails : Screen("claim_details/{claimId}") {
        fun createRoute(claimId: String) = "claim_details/$claimId"
    }
    object OfficerInspection : Screen("officer_inspection/{claimId}") {
        fun createRoute(claimId: String) = "officer_inspection/$claimId"
    }
    object NewClaim : Screen("new_claim")
    object FieldBoundary : Screen("field_boundary/{claimId}") {
        fun createRoute(claimId: String) = "field_boundary/$claimId"
    }
    object IVRSimulator : Screen("ivr_simulator")
}
