package com.cropguard.ai.data.model

import com.google.gson.annotations.SerializedName

data class IVRCallResponse(
    @SerializedName("success") val success: Boolean = false,
    @SerializedName("simulated") val simulated: Boolean = false,
    @SerializedName("claimId") val claimId: String = "",
    @SerializedName("farmerId") val farmerId: String? = null,
    @SerializedName("farmerName") val farmerName: String? = null,
    @SerializedName("maskedPhone") val maskedPhone: String? = null,
    @SerializedName("callSid") val callSid: String? = null,
    @SerializedName("callStatus") val callStatus: String = "queued",
    @SerializedName("language") val language: String = "en",
    @SerializedName("message") val message: String = ""
)

data class CallStatusResponse(
    @SerializedName("claimId") val claimId: String = "",
    @SerializedName("farmerId") val farmerId: String? = null,
    @SerializedName("farmerName") val farmerName: String? = null,
    @SerializedName("maskedPhone") val maskedPhone: String? = null,
    @SerializedName("claimStatus") val claimStatus: String = "",
    @SerializedName("twilioConfigured") val twilioConfigured: Boolean = false
)

data class IVRInputRequest(
    @SerializedName("phone") val phone: String,
    @SerializedName("input") val input: String,
    @SerializedName("sessionId") val sessionId: String? = null,
    @SerializedName("language") val language: String = "en"
)

data class IVRResponse(
    @SerializedName("sessionId") val sessionId: String = "",
    @SerializedName("sessionState") val sessionState: String = "",
    @SerializedName("message") val message: String = "",
    @SerializedName("data") val data: Map<String, Any>? = null
)
