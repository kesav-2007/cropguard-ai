package com.cropguard.ai.data.model

import com.google.gson.annotations.SerializedName

data class GeoJsonPolygon(
    @SerializedName("type") val type: String = "Polygon",
    @SerializedName("coordinates") val coordinates: List<List<List<Double>>> = emptyList() // List of rings, each ring is List of [longitude, latitude]
)

data class FieldBoundaryRequest(
    @SerializedName("geojson") val geojson: GeoJsonPolygon,
    @SerializedName("areaAcres") val areaAcres: Double? = null
)

data class FieldBoundaryResponse(
    @SerializedName("claim_id") val claimId: String = "",
    @SerializedName("geojson") val geojson: GeoJsonPolygon? = null,
    @SerializedName("areaAcres") val areaAcres: Double = 0.0,
    @SerializedName("centroid_lat") val centroidLat: Double? = null,
    @SerializedName("centroid_lon") val centroidLon: Double? = null
)

data class Sentinel2Metrics(
    @SerializedName("beforeDate") val beforeDate: String? = null,
    @SerializedName("afterDate") val afterDate: String? = null,
    @SerializedName("meanNdviBefore") val meanNdviBefore: Double? = null,
    @SerializedName("meanNdviAfter") val meanNdviAfter: Double? = null,
    @SerializedName("ndviDrop") val ndviDrop: Double? = null,
    @SerializedName("ndviDropPercent") val ndviDropPercent: Double? = null,
    @SerializedName("status") val status: String? = null
)

data class Sentinel1Metrics(
    @SerializedName("beforeDate") val beforeDate: String? = null,
    @SerializedName("afterDate") val afterDate: String? = null,
    @SerializedName("waterAffectedAreaAcres") val waterAffectedAreaAcres: Double? = null,
    @SerializedName("waterAffectedPercent") val waterAffectedPercent: Double? = null,
    @SerializedName("fieldAreaAcres") val fieldAreaAcres: Double? = null,
    @SerializedName("status") val status: String? = null
)

data class CombinedEvidenceResponse(
    @SerializedName("claimId") val claimId: String = "",
    @SerializedName("sentinel2") val sentinel2: Sentinel2Metrics? = null,
    @SerializedName("sentinel1") val sentinel1: Sentinel1Metrics? = null,
    @SerializedName("areaConsistency") val areaConsistency: Boolean = true,
    @SerializedName("droneSummary") val droneSummary: String? = null
)

data class AIAssessmentResponse(
    @SerializedName("id") val id: Int? = null,
    @SerializedName("claim_id") val claimId: String = "",
    @SerializedName("severity") val severity: String = "MEDIUM", // LOW, MEDIUM, HIGH, CRITICAL
    @SerializedName("evidence_summary") val evidenceSummary: List<String> = emptyList(),
    @SerializedName("consistency") val consistency: String = "HIGH", // HIGH, MODERATE, LOW
    @SerializedName("recommended_action") val recommendedAction: String = "OFFICER_REVIEW",
    @SerializedName("limitations") val limitations: List<String> = emptyList(),
    @SerializedName("confidence") val confidence: Double = 0.90,
    @SerializedName("model") val model: String = "gemini-3.5-flash"
)

data class ClaimReportResponse(
    @SerializedName("claim") val claim: ClaimResponse? = null,
    @SerializedName("farmer") val farmer: FarmerResponse? = null,
    @SerializedName("fieldBoundary") val fieldBoundary: FieldBoundaryResponse? = null,
    @SerializedName("evidence") val evidence: CombinedEvidenceResponse? = null,
    @SerializedName("aiAssessment") val aiAssessment: AIAssessmentResponse? = null,
    @SerializedName("reportPdfUrl") val reportPdfUrl: String? = null
)
