package com.cropguard.ai.ui.screens.auth

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Lock
import androidx.compose.material.icons.filled.Person
import androidx.compose.material.icons.filled.Sprout
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.cropguard.ai.R
import com.cropguard.ai.data.api.NetworkResult
import com.cropguard.ai.ui.components.LanguageSelector
import com.cropguard.ai.viewmodel.AuthViewModel

@Composable
fun LoginScreen(
    viewModel: AuthViewModel,
    onLoginSuccess: (role: String) -> Unit
) {
    var username by remember { mutableStateOf("FAR-2026-000001") }
    var password by remember { mutableStateOf("farmer123") }
    var isOfficerTab by remember { mutableStateOf(false) }

    val loginState by viewModel.loginState.collectAsState()
    val language by viewModel.language.collectAsState()

    LaunchedEffect(loginState) {
        if (loginState is NetworkResult.Success) {
            val role = if (isOfficerTab) "OFFICER" else "FARMER"
            onLoginSuccess(role)
        }
    }

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(Color(0xFF064E3B)),
        contentAlignment = Alignment.Center
    ) {
        Card(
            modifier = Modifier
                .fillMaxWidth()
                .padding(24.dp),
            shape = RoundedCornerShape(24.dp),
            colors = CardDefaults.cardColors(containerColor = Color.White),
            elevation = CardDefaults.cardElevation(defaultElevation = 8.dp)
        ) {
            Column(
                modifier = Modifier
                    .padding(24.dp)
                    .fillMaxWidth(),
                horizontalAlignment = Alignment.CenterHorizontally,
                verticalArrangement = Arrangement.spacedBy(16.dp)
            ) {
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Icon(
                        imageVector = Icons.Default.Sprout,
                        contentDescription = null,
                        tint = Color(0xFF047857),
                        modifier = Modifier.size(36.dp)
                    )
                    LanguageSelector(
                        currentLanguage = language,
                        onLanguageSelected = { viewModel.setLanguage(it) }
                    )
                }

                Text(
                    text = stringResource(id = R.string.login_title),
                    fontSize = 20.sp,
                    fontWeight = FontWeight.Bold,
                    color = Color(0xFF0F172A)
                )

                Text(
                    text = stringResource(id = R.string.gov_ap),
                    fontSize = 11.sp,
                    color = Color(0xFF64748B)
                )

                // Role Tab Switcher
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .background(Color(0xFFF1F5F9), shape = RoundedCornerShape(12.dp))
                        .padding(4.dp)
                ) {
                    Button(
                        onClick = {
                            isOfficerTab = false
                            username = "FAR-2026-000001"
                        },
                        modifier = Modifier.weight(1f),
                        shape = RoundedCornerShape(8.dp),
                        colors = ButtonDefaults.buttonColors(
                            containerColor = if (!isOfficerTab) Color(0xFF047857) else Color.Transparent,
                            contentColor = if (!isOfficerTab) Color.White else Color(0xFF64748B)
                        )
                    ) {
                        Text(text = "Farmer", fontSize = 12.sp, fontWeight = FontWeight.Bold)
                    }
                    Button(
                        onClick = {
                            isOfficerTab = true
                            username = "OFFICER-AP-001"
                        },
                        modifier = Modifier.weight(1f),
                        shape = RoundedCornerShape(8.dp),
                        colors = ButtonDefaults.buttonColors(
                            containerColor = if (isOfficerTab) Color(0xFF047857) else Color.Transparent,
                            contentColor = if (isOfficerTab) Color.White else Color(0xFF64748B)
                        )
                    ) {
                        Text(text = "Officer", fontSize = 12.sp, fontWeight = FontWeight.Bold)
                    }
                }

                OutlinedTextField(
                    value = username,
                    onValueChange = { username = it },
                    label = { Text(if (isOfficerTab) "Officer ID / Username" else "Farmer ID / Mobile Number") },
                    leadingIcon = { Icon(imageVector = Icons.Default.Person, contentDescription = null) },
                    modifier = Modifier.fillMaxWidth(),
                    shape = RoundedCornerShape(12.dp)
                )

                OutlinedTextField(
                    value = password,
                    onValueChange = { password = it },
                    label = { Text("Password") },
                    leadingIcon = { Icon(imageVector = Icons.Default.Lock, contentDescription = null) },
                    visualTransformation = PasswordVisualTransformation(),
                    keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password),
                    modifier = Modifier.fillMaxWidth(),
                    shape = RoundedCornerShape(12.dp)
                )

                if (loginState is NetworkResult.Error) {
                    Text(
                        text = (loginState as NetworkResult.Error).message ?: "Unable to connect to CropGaurd server.",
                        color = Color.Red,
                        fontSize = 12.sp,
                        fontWeight = FontWeight.SemiBold
                    )
                }

                Button(
                    onClick = {
                        viewModel.login(username, password)
                    },
                    enabled = loginState !is NetworkResult.Loading && username.isNotBlank(),
                    modifier = Modifier
                        .fillMaxWidth()
                        .height(48.dp),
                    shape = RoundedCornerShape(12.dp),
                    colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF064E3B))
                ) {
                    if (loginState is NetworkResult.Loading) {
                        CircularProgressIndicator(color = Color.White, modifier = Modifier.size(24.dp))
                    } else {
                        Text(text = "Sign In to Portal", fontWeight = FontWeight.Bold, fontSize = 14.sp)
                    }
                }

                // Demo Helper Notice
                Surface(
                    color = Color(0xFFFEF3C7),
                    shape = RoundedCornerShape(8.dp),
                    modifier = Modifier.fillMaxWidth()
                ) {
                    Text(
                        text = if (isOfficerTab) "Demo Credentials: OFFICER-AP-001 / officer123" else "Demo Credentials: FAR-2026-000001 / farmer123",
                        fontSize = 10.sp,
                        color = Color(0xFF92400E),
                        fontWeight = FontWeight.Bold,
                        modifier = Modifier.padding(8.dp)
                    )
                }
            }
        }
    }
}
