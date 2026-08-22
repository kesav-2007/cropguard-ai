package com.cropguard.ai

import android.app.Application
import com.cropguard.ai.data.api.ApiClient
import com.cropguard.ai.data.datastore.UserPreferences

class CropGuardApp : Application() {
    lateinit var userPreferences: UserPreferences
        private set

    override fun onCreate() {
        super.onCreate()
        userPreferences = UserPreferences(applicationContext)
        ApiClient.initialize(userPreferences)
    }
}
