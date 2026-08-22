package com.cropguard.ai.data.repository

import com.cropguard.ai.data.api.CropGuardApiService
import com.cropguard.ai.data.api.NetworkResult
import com.cropguard.ai.data.datastore.UserPreferences
import com.cropguard.ai.data.model.AuthTokenResponse
import com.cropguard.ai.data.model.LoginRequest
import com.cropguard.ai.data.model.UserDto

class AuthRepository(
    private val api: CropGuardApiService,
    private val userPrefs: UserPreferences
) {
    suspend fun login(username: String, password: String): NetworkResult<AuthTokenResponse> {
        return try {
            val response = api.login(LoginRequest(username, password))
            if (response.isSuccessful && response.body() != null) {
                val body = response.body()!!
                val token = body.accessToken
                val role = body.user?.role ?: if (username.contains("officer", ignoreCase = true)) "OFFICER" else "FARMER"
                val farmerId = body.user?.farmerId ?: "FAR-2026-000001"
                val name = body.user?.name ?: username

                userPrefs.saveAuth(token, role, farmerId, name)
                NetworkResult.Success(body)
            } else {
                NetworkResult.Error("Login failed: ${response.message()}")
            }
        } catch (e: Exception) {
            NetworkResult.Error("Unable to connect to CropGaurd server: ${e.localizedMessage}")
        }
    }

    suspend fun logout() {
        userPrefs.clearSession()
    }
}
