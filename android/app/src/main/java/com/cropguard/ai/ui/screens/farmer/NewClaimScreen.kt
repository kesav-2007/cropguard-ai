package com.cropguard.ai.ui.screens.farmer

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowBack
import androidx.compose.material.icons.filled.LocationOn
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.cropguard.ai.data.api.NetworkResult
import com.cropguard.ai.viewmodel.AuthViewModel
import com.cropguard.ai.viewmodel.ClaimViewModel

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun NewClaimScreen(
    authViewModel: AuthViewModel,
    claimViewModel: ClaimViewModel,
    onNavigateBack: () -> Unit,
    onClaimCreated: (claimId: String) -> Unit
) {
    val farmerId by authViewModel.farmerId.collectAsState()

    var surveyNumber by remember { mutableStateOf("45/2A") }
    var selectedCrop by remember { mutableStateOf("Paddy") }
    var areaAcres by remember { mutableStateOf("4.1") }
    var selectedDamageType by remember { mutableStateOf("Flood") }
    var damageDate by remember { mutableStateOf("2026-08-05") }
    var latitude by remember { mutableStateOf("16.7107") }
    var longitude by remember { mutableStateOf("81.0952") }

    val crops = listOf("Paddy", "Cotton", "Chilli", "Maize", "Groundnut")
    val damageTypes = listOf("Flood", "Drought", "Cyclone", "Pest", "Other")

    var cropExpanded by remember { mutableStateOf(false) }
    var damageExpanded by remember { mutableStateOf(false) }

    val createResult by claimViewModel.createClaimResult.collectAsState()

    LaunchedEffect(createResult) {
        if (createResult is NetworkResult.Success) {
            val created = (createResult as NetworkResult.Success).data
            if (created != null) {
                onClaimCreated(created.claimId)
            }
        }
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("New Insurance Claim Registration", fontSize = 16.sp, fontWeight = FontWeight.Bold) },
                navigationIcon = {
                    IconButton(onClick = onNavigateBack) {
                        Icon(imageVector = Icons.Default.ArrowBack, contentDescription = "Back", tint = Color.White)
                    }
                },
                colors = TopAppBarDefaults.topAppBarColors(containerColor = Color(0xFF064E3B), titleContentColor = Color.White)
            )
        }
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .background(Color(0xFFF8FAFC))
                .verticalScroll(rememberScrollState())
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(14.dp)
        ) {
            Text(text = "Farmer & Land Survey Details", fontSize = 14.sp, fontWeight = FontWeight.Bold, color = Color(0xFF0F172A))

            OutlinedTextField(
                value = farmerId,
                onValueChange = {},
                readOnly = true,
                label = { Text("Farmer ID") },
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(12.dp)
            )

            OutlinedTextField(
                value = surveyNumber,
                onValueChange = { surveyNumber = it },
                label = { Text("Land Survey Number (e.g. 45/2A)") },
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(12.dp)
            )

            // Crop Dropdown
            Box(modifier = Modifier.fillMaxWidth()) {
                OutlinedTextField(
                    value = selectedCrop,
                    onValueChange = {},
                    readOnly = true,
                    label = { Text("Crop Type") },
                    trailingIcon = {
                        IconButton(onClick = { cropExpanded = true }) {
                            Text("▼", fontSize = 12.sp)
                        }
                    },
                    modifier = Modifier.fillMaxWidth(),
                    shape = RoundedCornerShape(12.dp)
                )
                DropdownMenu(expanded = cropExpanded, onDismissRequest = { cropExpanded = false }) {
                    crops.forEach { c ->
                        DropdownMenuItem(text = { Text(c) }, onClick = { selectedCrop = c; cropExpanded = false })
                    }
                }
            }

            OutlinedTextField(
                value = areaAcres,
                onValueChange = { areaAcres = it },
                label = { Text("Cultivated Area (Acres)") },
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(12.dp)
            )

            // Damage Type Dropdown
            Box(modifier = Modifier.fillMaxWidth()) {
                OutlinedTextField(
                    value = selectedDamageType,
                    onValueChange = {},
                    readOnly = true,
                    label = { Text("Crop Damage Cause") },
                    trailingIcon = {
                        IconButton(onClick = { damageExpanded = true }) {
                            Text("▼", fontSize = 12.sp)
                        }
                    },
                    modifier = Modifier.fillMaxWidth(),
                    shape = RoundedCornerShape(12.dp)
                )
                DropdownMenu(expanded = damageExpanded, onDismissRequest = { damageExpanded = false }) {
                    damageTypes.forEach { d ->
                        DropdownMenuItem(text = { Text(d) }, onClick = { selectedDamageType = d; damageExpanded = false })
                    }
                }
            }

            OutlinedTextField(
                value = damageDate,
                onValueChange = { damageDate = it },
                label = { Text("Damage Occurrence Date (YYYY-MM-DD)") },
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(12.dp)
            )

            Text(text = "Field Centroid Coordinates (GPS)", fontSize = 14.sp, fontWeight = FontWeight.Bold, color = Color(0xFF0F172A))

            Row(horizontalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.fillMaxWidth()) {
                OutlinedTextField(
                    value = latitude,
                    onValueChange = { latitude = it },
                    label = { Text("Latitude") },
                    modifier = Modifier.weight(1f),
                    shape = RoundedCornerShape(12.dp)
                )
                OutlinedTextField(
                    value = longitude,
                    onValueChange = { longitude = it },
                    label = { Text("Longitude") },
                    modifier = Modifier.weight(1f),
                    shape = RoundedCornerShape(12.dp)
                )
            }

            Button(
                onClick = {
                    latitude = "16.7107"
                    longitude = "81.0952"
                },
                shape = RoundedCornerShape(12.dp),
                colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF047857)),
                modifier = Modifier.fillMaxWidth()
            ) {
                Icon(imageVector = Icons.Default.LocationOn, contentDescription = null, modifier = Modifier.size(18.dp))
                Spacer(modifier = Modifier.width(6.dp))
                Text(text = "Get Current GPS Location", fontSize = 12.sp)
            }

            if (createResult is NetworkResult.Error) {
                Text(
                    text = (createResult as NetworkResult.Error).message ?: "Claim submission failed.",
                    color = Color.Red,
                    fontSize = 12.sp
                )
            }

            Button(
                onClick = {
                    val area = areaAcres.toDoubleOrNull() ?: 1.0
                    val lat = latitude.toDoubleOrNull()
                    val lon = longitude.toDoubleOrNull()
                    claimViewModel.submitNewClaim(
                        farmerId = farmerId,
                        surveyNumber = surveyNumber,
                        crop = selectedCrop,
                        area = area,
                        damageType = selectedDamageType,
                        damageDate = damageDate,
                        lat = lat,
                        lon = lon
                    )
                },
                enabled = createResult !is NetworkResult.Loading && surveyNumber.isNotBlank(),
                modifier = Modifier
                    .fillMaxWidth()
                    .height(50.dp),
                shape = RoundedCornerShape(14.dp),
                colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF064E3B))
            ) {
                if (createResult is NetworkResult.Loading) {
                    CircularProgressIndicator(color = Color.White, modifier = Modifier.size(24.dp))
                } else {
                    Text(text = "Register Claim to Portal", fontWeight = FontWeight.Bold, fontSize = 14.sp)
                }
            }
        }
    }
}
