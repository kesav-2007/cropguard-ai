package com.cropguard.ai.data.model

import com.google.gson.annotations.SerializedName

data class FarmerResponse(
    @SerializedName("id") val id: Int? = null,
    @SerializedName("farmer_id") val farmerId: String = "",
    @SerializedName("name") val name: String = "",
    @SerializedName("phone") val phone: String = "",
    @SerializedName("district") val district: String = "",
    @SerializedName("mandal") val mandal: String = "",
    @SerializedName("village") val village: String = "",
    @SerializedName("language") val language: String? = "en",
    @SerializedName("created_at") val createdAt: String? = null
)

data class FarmerCreateRequest(
    @SerializedName("name") val name: String,
    @SerializedName("phone") val phone: String,
    @SerializedName("district") val district: String,
    @SerializedName("mandal") val mandal: String,
    @SerializedName("village") val village: String,
    @SerializedName("language") val language: String = "en"
)
