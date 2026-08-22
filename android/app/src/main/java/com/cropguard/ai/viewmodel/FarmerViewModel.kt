package com.cropguard.ai.viewmodel

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.cropguard.ai.data.api.NetworkResult
import com.cropguard.ai.data.model.ClaimResponse
import com.cropguard.ai.data.model.FarmerResponse
import com.cropguard.ai.data.repository.ClaimRepository
import com.cropguard.ai.data.repository.FarmerRepository
import kotlinx.coroutines.flow.*
import kotlinx.coroutines.launch

class FarmerViewModel(
    private val farmerRepository: FarmerRepository,
    private val claimRepository: ClaimRepository
) : ViewModel() {

    private val _farmerProfile = MutableStateFlow<NetworkResult<FarmerResponse>>(NetworkResult.Loading())
    val farmerProfile: StateFlow<NetworkResult<FarmerResponse>> = _farmerProfile.asStateFlow()

    private val _farmerClaims = MutableStateFlow<NetworkResult<List<ClaimResponse>>>(NetworkResult.Loading())
    val farmerClaims: StateFlow<NetworkResult<List<ClaimResponse>>> = _farmerClaims.asStateFlow()

    fun loadFarmerData(farmerId: String) {
        viewModelScope.launch {
            _farmerProfile.value = NetworkResult.Loading()
            _farmerProfile.value = farmerRepository.getFarmer(farmerId)

            _farmerClaims.value = NetworkResult.Loading()
            _farmerClaims.value = claimRepository.getFarmerClaims(farmerId)
        }
    }
}
