package com.cropguard.ai.data.api

import com.cropguard.ai.data.model.*
import retrofit2.Response
import retrofit2.http.*

interface CropGuardApiService {

    // Auth
    @POST("auth/login")
    suspend fun login(@Body request: LoginRequest): Response<AuthTokenResponse>

    @GET("auth/me")
    suspend fun getProfile(): Response<UserDto>

    // Farmers
    @GET("farmers/{farmer_id}")
    suspend fun getFarmer(@Path("farmer_id") farmerId: String): Response<FarmerResponse>

    @POST("farmers")
    suspend fun registerFarmer(@Body request: FarmerCreateRequest): Response<FarmerResponse>

    @GET("farmers/{farmer_id}/claims")
    suspend fun getFarmerClaims(@Path("farmer_id") farmerId: String): Response<List<ClaimResponse>>

    // Claims
    @POST("claims")
    suspend fun createClaim(@Body request: ClaimCreateRequest): Response<ClaimResponse>

    @GET("claims/{claim_id}")
    suspend fun getClaim(@Path("claim_id") claimId: String): Response<ClaimResponse>

    @PUT("claims/{claim_id}/status")
    suspend fun updateClaimStatus(
        @Path("claim_id") claimId: String,
        @Body request: ClaimStatusUpdateRequest
    ): Response<ClaimResponse>

    // Officer Portal
    @GET("officer/claims")
    suspend fun getOfficerClaims(
        @Query("status") status: String? = null,
        @Query("district") district: String? = null
    ): Response<List<ClaimResponse>>

    @GET("officer/stats")
    suspend fun getOfficerStats(): Response<OfficerStatsResponse>

    // Field Boundary GIS
    @POST("claims/{claim_id}/field-boundary")
    suspend fun saveFieldBoundary(
        @Path("claim_id") claimId: String,
        @Body request: FieldBoundaryRequest
    ): Response<FieldBoundaryResponse>

    @GET("claims/{claim_id}/field-boundary")
    suspend fun getFieldBoundary(@Path("claim_id") claimId: String): Response<FieldBoundaryResponse>

    // Satellite & AI Analysis Evidence
    @GET("claims/{claim_id}/analysis/evidence")
    suspend fun getClaimEvidence(@Path("claim_id") claimId: String): Response<CombinedEvidenceResponse>

    @POST("claims/{claim_id}/analysis/ai")
    suspend fun generateAIAssessment(@Path("claim_id") claimId: String): Response<AIAssessmentResponse>

    @GET("claims/{claim_id}/analysis/report")
    suspend fun getClaimReport(@Path("claim_id") claimId: String): Response<ClaimReportResponse>

    // IVR Telephony
    @POST("ivr/call/{claim_id}")
    suspend fun initiateIVRCall(@Path("claim_id") claimId: String): Response<IVRCallResponse>

    @GET("ivr/call/{claim_id}/status")
    suspend fun getCallStatus(@Path("claim_id") claimId: String): Response<CallStatusResponse>

    @POST("ivr/session")
    suspend fun sendIVRInput(@Body request: IVRInputRequest): Response<IVRResponse>
}
