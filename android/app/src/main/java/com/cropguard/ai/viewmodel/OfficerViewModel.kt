package com.cropguard.ai.viewmodel

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.cropguard.ai.data.api.NetworkResult
import com.cropguard.ai.data.model.ClaimResponse
import com.cropguard.ai.data.model.OfficerStatsResponse
import com.cropguard.ai.data.repository.ClaimRepository
import kotlinx.coroutines.flow.*
import kotlinx.coroutines.launch

class OfficerViewModel(private val repository: ClaimRepository) : ViewModel() {

    private val _officerClaims = MutableStateFlow<NetworkResult<List<ClaimResponse>>>(NetworkResult.Loading())
    val officerClaims: StateFlow<NetworkResult<List<ClaimResponse>>> = _officerClaims.asStateFlow()

    private val _officerStats = MutableStateFlow<NetworkResult<OfficerStatsResponse>>(NetworkResult.Loading())
    val officerStats: StateFlow<NetworkResult<OfficerStatsResponse>> = _officerStats.asStateFlow()

    private val _updateStatusResult = MutableStateFlow<NetworkResult<ClaimResponse>?>(null)
    val updateStatusResult: StateFlow<NetworkResult<ClaimResponse>?> = _updateStatusResult.asStateFlow()

    fun loadOfficerDashboard(statusFilter: String? = null, districtFilter: String? = null) {
        viewModelScope.launch {
            _officerClaims.value = NetworkResult.Loading()
            _officerClaims.value = repository.getOfficerClaims(statusFilter, districtFilter)

            _officerStats.value = NetworkResult.Loading()
            _officerStats.value = repository.getOfficerStats()
        }
    }

    fun updateClaimStatus(claimId: String, newStatus: String, remarks: String? = null) {
        viewModelScope.launch {
            _updateStatusResult.value = NetworkResult.Loading()
            _updateStatusResult.value = repository.updateClaimStatus(claimId, newStatus, remarks)
            loadOfficerDashboard()
        }
    }
}
