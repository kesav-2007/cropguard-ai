package com.cropguard.ai.data.model

import com.google.gson.annotations.SerializedName

data class ClaimResponse(
    @SerializedName("id") val id: Int? = null,
    @SerializedName("claim_id") val claimId: String = "",
    @SerializedName("farmer_id") val farmerId: String = "",
    @SerializedName("survey_number") val surveyNumber: String = "",
    @SerializedName("crop") val crop: String = "",
    @SerializedName("cultivated_area_acres") val cultivatedAreaAcres: Double = 0.0,
    @SerializedName("damage_type") val damageType: String = "",
    @SerializedName("damage_date") val damageDate: String = "",
    @SerializedName("status") val status: String = "REGISTERED",
    @SerializedName("latitude") val latitude: Double? = null,
    @SerializedName("longitude") val longitude: Double? = null,
    @SerializedName("created_at") val createdAt: String? = null,
    @SerializedName("updated_at") val updatedAt: String? = null,
    @SerializedName("farmer") val farmer: FarmerResponse? = null
)

data class ClaimCreateRequest(
    @SerializedName("farmer_id") val farmerId: String,
    @SerializedName("survey_number") val surveyNumber: String,
    @SerializedName("crop") val crop: String,
    @SerializedName("cultivated_area_acres") val cultivatedAreaAcres: Double,
    @SerializedName("damage_type") val damageType: String,
    @SerializedName("damage_date") val damageDate: String,
    @SerializedName("latitude") val latitude: Double? = null,
    @SerializedName("longitude") val longitude: Double? = null
)

data class ClaimStatusUpdateRequest(
    @SerializedName("status") val status: String,
    @SerializedName("remarks") val remarks: String? = null
)

data class OfficerStatsResponse(
    @SerializedName("total_claims") val totalClaims: Int = 0,
    @SerializedName("pending_review") val pendingReview: Int = 0,
    @SerializedName("approved_claims") val approvedClaims: Int = 0,
    @SerializedName("rejected_claims") val rejectedClaims: Int = 0,
    @SerializedName("total_payout_amount") val totalPayoutAmount: Double = 0.0
)
