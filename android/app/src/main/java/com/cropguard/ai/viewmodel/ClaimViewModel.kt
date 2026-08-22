package com.cropguard.ai.viewmodel

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.cropguard.ai.data.api.NetworkResult
import com.cropguard.ai.data.model.*
import com.cropguard.ai.data.repository.ClaimRepository
import kotlinx.coroutines.flow.*
import kotlinx.coroutines.launch

class ClaimViewModel(private val repository: ClaimRepository) : ViewModel() {

    private val _currentClaim = MutableStateFlow<NetworkResult<ClaimResponse>>(NetworkResult.Loading())
    val currentClaim: StateFlow<NetworkResult<ClaimResponse>> = _currentClaim.asStateFlow()

    private val _claimEvidence = MutableStateFlow<NetworkResult<CombinedEvidenceResponse>>(NetworkResult.Loading())
    val claimEvidence: StateFlow<NetworkResult<CombinedEvidenceResponse>> = _claimEvidence.asStateFlow()

    private val _aiAssessment = MutableStateFlow<NetworkResult<AIAssessmentResponse>>(NetworkResult.Loading())
    val aiAssessment: StateFlow<NetworkResult<AIAssessmentResponse>> = _aiAssessment.asStateFlow()

    private val _fieldBoundary = MutableStateFlow<NetworkResult<FieldBoundaryResponse>>(NetworkResult.Loading())
    val fieldBoundary: StateFlow<NetworkResult<FieldBoundaryResponse>> = _fieldBoundary.asStateFlow()

    private val _claimReport = MutableStateFlow<NetworkResult<ClaimReportResponse>>(NetworkResult.Loading())
    val claimReport: StateFlow<NetworkResult<ClaimReportResponse>> = _claimReport.asStateFlow()

    private val _createClaimResult = MutableStateFlow<NetworkResult<ClaimResponse>?>(null)
    val createClaimResult: StateFlow<NetworkResult<ClaimResponse>?> = _createClaimResult.asStateFlow()

    fun loadClaimDetails(claimId: String) {
        viewModelScope.launch {
            _currentClaim.value = NetworkResult.Loading()
            _currentClaim.value = repository.getClaim(claimId)

            _fieldBoundary.value = NetworkResult.Loading()
            _fieldBoundary.value = repository.getFieldBoundary(claimId)

            _claimEvidence.value = NetworkResult.Loading()
            _claimEvidence.value = repository.getClaimEvidence(claimId)

            _aiAssessment.value = NetworkResult.Loading()
            _aiAssessment.value = repository.generateAIAssessment(claimId)

            _claimReport.value = NetworkResult.Loading()
            _claimReport.value = repository.getClaimReport(claimId)
        }
    }

    fun submitNewClaim(
        farmerId: String,
        surveyNumber: String,
        crop: String,
        area: Double,
        damageType: String,
        damageDate: String,
        lat: Double?,
        lon: Double?
    ) {
        viewModelScope.launch {
            _createClaimResult.value = NetworkResult.Loading()
            val request = ClaimCreateRequest(
                farmerId = farmerId,
                surveyNumber = surveyNumber,
                crop = crop,
                cultivatedAreaAcres = area,
                damageType = damageType,
                damageDate = damageDate,
                latitude = lat,
                longitude = lon
            )
            _createClaimResult.value = repository.createClaim(request)
        }
    }

    fun saveFieldBoundary(claimId: String, polygon: GeoJsonPolygon, areaAcres: Double) {
        viewModelScope.launch {
            _fieldBoundary.value = NetworkResult.Loading()
            val req = FieldBoundaryRequest(geojson = polygon, areaAcres = areaAcres)
            _fieldBoundary.value = repository.saveFieldBoundary(claimId, req)
        }
    }
}
