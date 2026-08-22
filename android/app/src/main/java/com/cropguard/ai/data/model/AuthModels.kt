package com.cropguard.ai.data.model

import com.google.gson.annotations.SerializedName

data class LoginRequest(
    @SerializedName("username") val username: String,
    @SerializedName("password") val password: String
)

data class AuthTokenResponse(
    @SerializedName("access_token") val accessToken: String,
    @SerializedName("token_type") val tokenType: String = "bearer",
    @SerializedName("user") val user: UserDto? = null
)

data class UserDto(
    @SerializedName("id") val id: Int = 1,
    @SerializedName("username") val username: String = "",
    @SerializedName("name") val name: String = "",
    @SerializedName("role") val role: String = "FARMER", // FARMER, OFFICER, ADMIN
    @SerializedName("farmer_id") val farmerId: String? = null,
    @SerializedName("officer_id") val officerId: String? = null
)
