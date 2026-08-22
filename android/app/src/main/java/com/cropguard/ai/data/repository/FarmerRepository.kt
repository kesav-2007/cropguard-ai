package com.cropguard.ai.data.repository

import com.cropguard.ai.data.api.CropGuardApiService
import com.cropguard.ai.data.api.NetworkResult
import com.cropguard.ai.data.model.FarmerCreateRequest
import com.cropguard.ai.data.model.FarmerResponse

class FarmerRepository(private val api: CropGuardApiService) {

    suspend fun getFarmer(farmerId: String): NetworkResult<FarmerResponse> {
        return try {
            val response = api.getFarmer(farmerId)
            if (response.isSuccessful && response.body() != null) {
                NetworkResult.Success(response.body()!!)
            } else {
                NetworkResult.Error("Farmer profile unavailable.")
            }
        } catch (e: Exception) {
            NetworkResult.Error("Network error: ${e.localizedMessage}")
        }
    }

    suspend fun registerFarmer(request: FarmerCreateRequest): NetworkResult<FarmerResponse> {
        return try {
            val response = api.registerFarmer(request)
            if (response.isSuccessful && response.body() != null) {
                NetworkResult.Success(response.body()!!)
            } else {
                NetworkResult.Error("Farmer registration failed.")
            }
        } catch (e: Exception) {
            NetworkResult.Error("Network error: ${e.localizedMessage}")
        }
    }
}
