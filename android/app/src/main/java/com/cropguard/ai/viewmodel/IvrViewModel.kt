package com.cropguard.ai.viewmodel

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.cropguard.ai.data.api.NetworkResult
import com.cropguard.ai.data.model.CallStatusResponse
import com.cropguard.ai.data.model.IVRCallResponse
import com.cropguard.ai.data.model.IVRResponse
import com.cropguard.ai.data.repository.IvrRepository
import kotlinx.coroutines.flow.*
import kotlinx.coroutines.launch

class IvrViewModel(private val repository: IvrRepository) : ViewModel() {

    private val _callState = MutableStateFlow<NetworkResult<IVRCallResponse>?>(null)
    val callState: StateFlow<NetworkResult<IVRCallResponse>?> = _callState.asStateFlow()

    private val _callStatus = MutableStateFlow<NetworkResult<CallStatusResponse>>(NetworkResult.Loading())
    val callStatus: StateFlow<NetworkResult<CallStatusResponse>> = _callStatus.asStateFlow()

    private val _ivrSessionState = MutableStateFlow<NetworkResult<IVRResponse>?>(null)
    val ivrSessionState: StateFlow<NetworkResult<IVRResponse>?> = _ivrSessionState.asStateFlow()

    fun initiateIVRCall(claimId: String) {
        viewModelScope.launch {
            _callState.value = NetworkResult.Loading()
            _callState.value = repository.initiateIVRCall(claimId)
        }
    }

    fun getCallStatus(claimId: String) {
        viewModelScope.launch {
            _callStatus.value = repository.getCallStatus(claimId)
        }
    }

    fun sendIVRInput(phone: String, digit: String, sessionId: String?, lang: String = "en") {
        viewModelScope.launch {
            _ivrSessionState.value = NetworkResult.Loading()
            _ivrSessionState.value = repository.sendIVRInput(phone, digit, sessionId, lang)
        }
    }
}
