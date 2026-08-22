package com.cropguard.ai.viewmodel

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.cropguard.ai.data.api.NetworkResult
import com.cropguard.ai.data.datastore.UserPreferences
import com.cropguard.ai.data.model.AuthTokenResponse
import com.cropguard.ai.data.repository.AuthRepository
import kotlinx.coroutines.flow.*
import kotlinx.coroutines.launch

class AuthViewModel(
    private val repository: AuthRepository,
    private val userPrefs: UserPreferences
) : ViewModel() {

    private val _loginState = MutableStateFlow<NetworkResult<AuthTokenResponse>?>(null)
    val loginState: StateFlow<NetworkResult<AuthTokenResponse>?> = _loginState.asStateFlow()

    val userRole: StateFlow<String> = userPrefs.userRole.stateIn(
        scope = viewModelScope,
        started = SharingStarted.WhileSubscribed(5000),
        initialValue = "FARMER"
    )

    val farmerId: StateFlow<String> = userPrefs.farmerId.stateIn(
        scope = viewModelScope,
        started = SharingStarted.WhileSubscribed(5000),
        initialValue = "FAR-2026-000001"
    )

    val userName: StateFlow<String> = userPrefs.userName.stateIn(
        scope = viewModelScope,
        started = SharingStarted.WhileSubscribed(5000),
        initialValue = "Ravi Kumar"
    )

    val authToken: StateFlow<String?> = userPrefs.authToken.stateIn(
        scope = viewModelScope,
        started = SharingStarted.WhileSubscribed(5000),
        initialValue = null
    )

    val language: StateFlow<String> = userPrefs.language.stateIn(
        scope = viewModelScope,
        started = SharingStarted.WhileSubscribed(5000),
        initialValue = "en"
    )

    fun login(username: String, password: String) {
        viewModelScope.launch {
            _loginState.value = NetworkResult.Loading()
            _loginState.value = repository.login(username, password)
        }
    }

    fun setLanguage(lang: String) {
        viewModelScope.launch {
            userPrefs.saveLanguage(lang)
        }
    }

    fun logout() {
        viewModelScope.launch {
            repository.logout()
            _loginState.value = null
        }
    }
}
