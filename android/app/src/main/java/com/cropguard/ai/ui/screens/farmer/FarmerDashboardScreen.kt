package com.cropguard.ai.ui.screens.farmer

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.cropguard.ai.data.api.NetworkResult
import com.cropguard.ai.data.model.ClaimResponse
import com.cropguard.ai.data.model.FarmerResponse
import com.cropguard.ai.ui.components.StatusBadge
import com.cropguard.ai.viewmodel.AuthViewModel
import com.cropguard.ai.viewmodel.FarmerViewModel

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun FarmerDashboardScreen(
    authViewModel: AuthViewModel,
    farmerViewModel: FarmerViewModel,
    onNavigateToClaimDetails: (claimId: String) -> Unit,
    onNavigateToNewClaim: () -> Unit,
    onNavigateToFieldBoundary: (claimId: String) -> Unit,
    onNavigateToIVR: () -> Unit,
    onLogout: () -> Unit
) {
    val farmerId by authViewModel.farmerId.collectAsState()
    val farmerProfile by farmerViewModel.farmerProfile.collectAsState()
    val farmerClaims by farmerViewModel.farmerClaims.collectAsState()

    LaunchedEffect(farmerId) {
        farmerViewModel.loadFarmerData(farmerId)
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Farmer Dashboard — CropGaurd AI", fontSize = 16.sp, fontWeight = FontWeight.Bold) },
                colors = TopAppBarDefaults.topAppBarColors(
                    containerColor = Color(0xFF064E3B),
                    titleContentColor = Color.White
                ),
                actions = {
                    IconButton(onClick = onNavigateToIVR) {
                        Icon(imageVector = Icons.Default.Phone, contentDescription = "IVR Keypad Line", tint = Color.White)
                    }
                    IconButton(onClick = onLogout) {
                        Icon(imageVector = Icons.Default.ExitToApp, contentDescription = "Sign Out", tint = Color.White)
                    }
                }
            )
        },
        floatingActionButton = {
            ExtendedFloatingActionButton(
                onClick = onNavigateToNewClaim,
                containerColor = Color(0xFF047857),
                contentColor = Color.White
            ) {
                Icon(imageVector = Icons.Default.Add, contentDescription = null)
                Spacer(modifier = Modifier.width(6.dp))
                Text(text = "Submit New Claim", fontWeight = FontWeight.Bold)
            }
        }
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .background(Color(0xFFF8FAFC))
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(16.dp)
        ) {
            // Farmer Profile Banner Card
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(16.dp),
                colors = CardDefaults.cardColors(containerColor = Color(0xFF064E3B)),
                elevation = CardDefaults.cardElevation(defaultElevation = 4.dp)
            ) {
                Column(modifier = Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    val farmer = (farmerProfile as? NetworkResult.Success)?.data

                    Text(
                        text = farmer?.name ?: "Ravi Kumar",
                        color = Color.White,
                        fontSize = 20.sp,
                        fontWeight = FontWeight.Bold
                    )
                    Text(
                        text = "Farmer ID: ${farmer?.farmerId ?: farmerId} • Phone: ${farmer?.phone ?: "9876543210"}",
                        color = Color(0xFFA7F3D0),
                        fontSize = 12.sp,
                        fontWeight = FontWeight.Medium
                    )
                    Text(
                        text = "Location: ${farmer?.village ?: "Vemuru"}, ${farmer?.mandal ?: "Vemuru"} Mandal, ${farmer?.district ?: "Guntur"} District",
                        color = Color(0xFFD1FAE5),
                        fontSize = 11.sp
                    )
                }
            }

            // Quick Actions Bar
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.fillMaxWidth()) {
                Button(
                    onClick = onNavigateToNewClaim,
                    modifier = Modifier.weight(1f),
                    shape = RoundedCornerShape(12.dp),
                    colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF047857))
                ) {
                    Icon(imageVector = Icons.Default.Add, contentDescription = null, modifier = Modifier.size(16.dp))
                    Spacer(modifier = Modifier.width(4.dp))
                    Text(text = "New Claim", fontSize = 11.sp)
                }
                Button(
                    onClick = { onNavigateToFieldBoundary("CLM-2026-000003") },
                    modifier = Modifier.weight(1f),
                    shape = RoundedCornerShape(12.dp),
                    colors = ButtonDefaults.buttonColors(containerColor = Color(0xFFD97706))
                ) {
                    Icon(imageVector = Icons.Default.Map, contentDescription = null, modifier = Modifier.size(16.dp))
                    Spacer(modifier = Modifier.width(4.dp))
                    Text(text = "GIS Boundary", fontSize = 11.sp)
                }
            }

            Text(
                text = "Your Insurance Claims Records",
                fontSize = 16.sp,
                fontWeight = FontWeight.Bold,
                color = Color(0xFF0F172A)
            )

            // Active Claims List
            when (farmerClaims) {
                is NetworkResult.Loading -> {
                    Box(modifier = Modifier.fillMaxWidth().height(150.dp), contentAlignment = Alignment.Center) {
                        CircularProgressIndicator(color = Color(0xFF047857))
                    }
                }
                is NetworkResult.Error -> {
                    Text(
                        text = farmerClaims.message ?: "Unable to load claims.",
                        color = Color.Red,
                        fontSize = 12.sp
                    )
                }
                is NetworkResult.Success -> {
                    val claims = farmerClaims.data ?: emptyList()
                    if (claims.isEmpty()) {
                        Box(modifier = Modifier.fillMaxWidth().height(120.dp), contentAlignment = Alignment.Center) {
                            Text(text = "No active insurance claims found.", color = Color.Gray, fontSize = 13.sp)
                        }
                    } else {
                        LazyColumn(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                            items(claims) { claim ->
                                ClaimItemCard(
                                    claim = claim,
                                    onClick = { onNavigateToClaimDetails(claim.claimId) }
                                )
                            }
                        }
                    }
                }
            }
        }
    }
}

@Composable
fun ClaimItemCard(claim: ClaimResponse, onClick: () -> Unit) {
    Card(
        modifier = Modifier
            .fillMaxWidth()
            .clickable { onClick() },
        shape = RoundedCornerShape(12.dp),
        colors = CardDefaults.cardColors(containerColor = Color.White),
        elevation = CardDefaults.cardElevation(defaultElevation = 2.dp)
    ) {
        Row(
            modifier = Modifier
                .padding(16.dp)
                .fillMaxWidth(),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically
        ) {
            Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                Text(text = claim.claimId, fontWeight = FontWeight.ExtraBold, fontSize = 15.sp, color = Color(0xFF0F172A))
                Text(text = "Crop: ${claim.crop} • Area: ${claim.cultivatedAreaAcres} Acres", fontSize = 12.sp, color = Color(0xFF475569))
                Text(text = "Survey: ${claim.surveyNumber} • Loss: ${claim.damageType}", fontSize = 11.sp, color = Color(0xFF64748B))
            }
            StatusBadge(status = claim.status)
        }
    }
}
