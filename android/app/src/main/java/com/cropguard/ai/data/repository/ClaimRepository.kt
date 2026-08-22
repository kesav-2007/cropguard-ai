package com.cropguard.ai.data.repository

import com.cropguard.ai.data.api.CropGuardApiService
import com.cropguard.ai.data.api.NetworkResult
import com.cropguard.ai.data.model.*

class ClaimRepository(private val api: CropGuardApiService) {

    suspend fun getFarmerClaims(farmerId: String): NetworkResult<List<ClaimResponse>> {
        return try {
            val response = api.getFarmerClaims(farmerId)
            if (response.isSuccessful && response.body() != null) {
                NetworkResult.Success(response.body()!!)
            } else {
                NetworkResult.Error("Unable to load claims for farmer.")
            }
        } catch (e: Exception) {
            NetworkResult.Error("Network error: ${e.localizedMessage}")
        }
    }

    suspend fun getClaim(claimId: String): NetworkResult<ClaimResponse> {
        return try {
            val response = api.getClaim(claimId)
            if (response.isSuccessful && response.body() != null) {
                NetworkResult.Success(response.body()!!)
            } else {
                NetworkResult.Error("Claim '$claimId' not found.")
            }
        } catch (e: Exception) {
            NetworkResult.Error("Network error: ${e.localizedMessage}")
        }
    }

    suspend fun createClaim(request: ClaimCreateRequest): NetworkResult<ClaimResponse> {
        return try {
            val response = api.createClaim(request)
            if (response.isSuccessful && response.body() != null) {
                NetworkResult.Success(response.body()!!)
            } else {
                NetworkResult.Error("Failed to register claim: ${response.message()}")
            }
        } catch (e: Exception) {
            NetworkResult.Error("Network error: ${e.localizedMessage}")
        }
    }

    suspend fun getOfficerClaims(status: String? = null, district: String? = null): NetworkResult<List<ClaimResponse>> {
        return try {
            val response = api.getOfficerClaims(status, district)
            if (response.isSuccessful && response.body() != null) {
                NetworkResult.Success(response.body()!!)
            } else {
                NetworkResult.Error("Unable to load officer claims.")
            }
        } catch (e: Exception) {
            NetworkResult.Error("Network error: ${e.localizedMessage}")
        }
    }

    suspend fun getOfficerStats(): NetworkResult<OfficerStatsResponse> {
        return try {
            val response = api.getOfficerStats()
            if (response.isSuccessful && response.body() != null) {
                NetworkResult.Success(response.body()!!)
            } else {
                NetworkResult.Error("Unable to load officer stats.")
            }
        } catch (e: Exception) {
            NetworkResult.Error("Network error: ${e.localizedMessage}")
        }
    }

    suspend fun saveFieldBoundary(claimId: String, request: FieldBoundaryRequest): NetworkResult<FieldBoundaryResponse> {
        return try {
            val response = api.saveFieldBoundary(claimId, request)
            if (response.isSuccessful && response.body() != null) {
                NetworkResult.Success(response.body()!!)
            } else {
                NetworkResult.Error("Failed to save field boundary.")
            }
        } catch (e: Exception) {
            NetworkResult.Error("Network error: ${e.localizedMessage}")
        }
    }

    suspend fun getFieldBoundary(claimId: String): NetworkResult<FieldBoundaryResponse> {
        return try {
            val response = api.getFieldBoundary(claimId)
            if (response.isSuccessful && response.body() != null) {
                NetworkResult.Success(response.body()!!)
            } else {
                NetworkResult.Error("Field boundary polygon not found.")
            }
        } catch (e: Exception) {
            NetworkResult.Error("Network error: ${e.localizedMessage}")
        }
    }

    suspend fun getClaimEvidence(claimId: String): NetworkResult<CombinedEvidenceResponse> {
        return try {
            val response = api.getClaimEvidence(claimId)
            if (response.isSuccessful && response.body() != null) {
                NetworkResult.Success(response.body()!!)
            } else {
                NetworkResult.Error("Satellite evidence not available.")
            }
        } catch (e: Exception) {
            NetworkResult.Error("Network error: ${e.localizedMessage}")
        }
    }

    suspend fun generateAIAssessment(claimId: String): NetworkResult<AIAssessmentResponse> {
        return try {
            val response = api.generateAIAssessment(claimId)
            if (response.isSuccessful && response.body() != null) {
                NetworkResult.Success(response.body()!!)
            } else {
                NetworkResult.Error("AI Assessment generation failed.")
            }
        } catch (e: Exception) {
            NetworkResult.Error("Network error: ${e.localizedMessage}")
        }
    }

    suspend fun getClaimReport(claimId: String): NetworkResult<ClaimReportResponse> {
        return try {
            val response = api.getClaimReport(claimId)
            if (response.isSuccessful && response.body() != null) {
                NetworkResult.Success(response.body()!!)
            } else {
                NetworkResult.Error("Claim report not found.")
            }
        } catch (e: Exception) {
            NetworkResult.Error("Network error: ${e.localizedMessage}")
        }
    }

    suspend fun updateClaimStatus(claimId: String, statusStr: String, remarks: String? = null): NetworkResult<ClaimResponse> {
        return try {
            val response = api.updateClaimStatus(claimId, ClaimStatusUpdateRequest(statusStr, remarks))
            if (response.isSuccessful && response.body() != null) {
                NetworkResult.Success(response.body()!!)
            } else {
                NetworkResult.Error("Status update failed.")
            }
        } catch (e: Exception) {
            NetworkResult.Error("Network error: ${e.localizedMessage}")
        }
    }
}
