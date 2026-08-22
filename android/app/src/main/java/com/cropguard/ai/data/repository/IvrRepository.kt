package com.cropguard.ai.data.repository

import com.cropguard.ai.data.api.CropGuardApiService
import com.cropguard.ai.data.api.NetworkResult
import com.cropguard.ai.data.model.CallStatusResponse
import com.cropguard.ai.data.model.IVRCallResponse
import com.cropguard.ai.data.model.IVRInputRequest
import com.cropguard.ai.data.model.IVRResponse

class IvrRepository(private val api: CropGuardApiService) {

    suspend fun initiateIVRCall(claimId: String): NetworkResult<IVRCallResponse> {
        return try {
            val response = api.initiateIVRCall(claimId)
            if (response.isSuccessful && response.body() != null) {
                NetworkResult.Success(response.body()!!)
            } else {
                NetworkResult.Error("Unable to initiate PSTN voice call: ${response.message()}")
            }
        } catch (e: Exception) {
            NetworkResult.Error("Network error: ${e.localizedMessage}")
        }
    }

    suspend fun getCallStatus(claimId: String): NetworkResult<CallStatusResponse> {
        return try {
            val response = api.getCallStatus(claimId)
            if (response.isSuccessful && response.body() != null) {
                NetworkResult.Success(response.body()!!)
            } else {
                NetworkResult.Error("Call status unavailable.")
            }
        } catch (e: Exception) {
            NetworkResult.Error("Network error: ${e.localizedMessage}")
        }
    }

    suspend fun sendIVRInput(phone: String, input: String, sessionId: String?, language: String = "en"): NetworkResult<IVRResponse> {
        return try {
            val response = api.sendIVRInput(IVRInputRequest(phone, input, sessionId, language))
            if (response.isSuccessful && response.body() != null) {
                NetworkResult.Success(response.body()!!)
            } else {
                NetworkResult.Error("Keypad simulation error.")
            }
        } catch (e: Exception) {
            NetworkResult.Error("Network error: ${e.localizedMessage}")
        }
    }
}
