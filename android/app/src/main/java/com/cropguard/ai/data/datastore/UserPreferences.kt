package com.cropguard.ai.data.datastore

import android.content.Context
import androidx.datastore.core.DataStore
import androidx.datastore.preferences.core.*
import androidx.datastore.preferences.preferencesDataStore
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.map

private val Context.dataStore: DataStore<Preferences> by preferencesDataStore(name = "cropguard_user_prefs")

class UserPreferences(context: Context) {
    private val dataStore = context.dataStore

    companion object {
        val TOKEN_KEY = stringPreferencesKey("auth_token")
        val USER_ROLE_KEY = stringPreferencesKey("user_role")
        val FARMER_ID_KEY = stringPreferencesKey("farmer_id")
        val USER_NAME_KEY = stringPreferencesKey("user_name")
        val LANGUAGE_KEY = stringPreferencesKey("app_language")
    }

    val authToken: Flow<String?> = dataStore.data.map { prefs ->
        prefs[TOKEN_KEY]
    }

    val userRole: Flow<String> = dataStore.data.map { prefs ->
        prefs[USER_ROLE_KEY] ?: "FARMER"
    }

    val farmerId: Flow<String> = dataStore.data.map { prefs ->
        prefs[FARMER_ID_KEY] ?: "FAR-2026-000001"
    }

    val userName: Flow<String> = dataStore.data.map { prefs ->
        prefs[USER_NAME_KEY] ?: "Ravi Kumar"
    }

    val language: Flow<String> = dataStore.data.map { prefs ->
        prefs[LANGUAGE_KEY] ?: "en"
    }

    suspend fun saveAuth(token: String, role: String, farmerId: String?, name: String) {
        dataStore.edit { prefs ->
            prefs[TOKEN_KEY] = token
            prefs[USER_ROLE_KEY] = role
            if (!farmerId.isNullOrEmpty()) {
                prefs[FARMER_ID_KEY] = farmerId
            }
            prefs[USER_NAME_KEY] = name
        }
    }

    suspend fun saveLanguage(lang: String) {
        dataStore.edit { prefs ->
            prefs[LANGUAGE_KEY] = lang
        }
    }

    suspend fun clearSession() {
        dataStore.edit { prefs ->
            prefs.remove(TOKEN_KEY)
            prefs.remove(USER_ROLE_KEY)
            prefs.remove(FARMER_ID_KEY)
            prefs.remove(USER_NAME_KEY)
        }
    }
}
