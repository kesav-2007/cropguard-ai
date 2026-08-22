package com.cropguard.ai.ui.screens.officer

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ExitToApp
import androidx.compose.material.icons.filled.Phone
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material.icons.filled.Search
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
import com.cropguard.ai.ui.components.StatusBadge
import com.cropguard.ai.viewmodel.IvrViewModel
import com.cropguard.ai.viewmodel.OfficerViewModel

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun OfficerDashboardScreen(
    officerViewModel: OfficerViewModel,
    ivrViewModel: IvrViewModel,
    onNavigateToInspection: (claimId: String) -> Unit,
    onLogout: () -> Unit
) {
    val claimsState by officerViewModel.officerClaims.collectAsState()
    val statsState by officerViewModel.officerStats.collectAsState()
    val callState by ivrViewModel.callState.collectAsState()

    var activeCallClaimId by remember { mutableStateOf<String?>(null) }

    LaunchedEffect(Unit) {
        officerViewModel.loadOfficerDashboard()
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Officer Dashboard — CropGaurd AI", fontSize = 16.sp, fontWeight = FontWeight.Bold) },
                colors = TopAppBarDefaults.topAppBarColors(containerColor = Color(0xFF0F172A), titleContentColor = Color.White),
                actions = {
                    IconButton(onClick = { officerViewModel.loadOfficerDashboard() }) {
                        Icon(imageVector = Icons.Default.Refresh, contentDescription = "Refresh", tint = Color.White)
                    }
                    IconButton(onClick = onLogout) {
                        Icon(imageVector = Icons.Default.ExitToApp, contentDescription = "Logout", tint = Color.White)
                    }
                }
            )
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
            // Stats Grid Banner
            if (statsState is NetworkResult.Success) {
                val stats = (statsState as NetworkResult.Success).data!!
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.fillMaxWidth()) {
                    StatBox(title = "Total Claims", value = "${stats.totalClaims}", color = Color(0xFF0F172A), modifier = Modifier.weight(1f))
                    StatBox(title = "Pending Review", value = "${stats.pendingReview}", color = Color(0xFFD97706), modifier = Modifier.weight(1f))
                    StatBox(title = "Approved", value = "${stats.approvedClaims}", color = Color(0xFF047857), modifier = Modifier.weight(1f))
                    StatBox(title = "Rejected", value = "${stats.rejectedClaims}", color = Color(0xFFB91C1C), modifier = Modifier.weight(1f))
                }
            }

            if (callState is NetworkResult.Success && activeCallClaimId != null) {
                val msg = (callState as NetworkResult.Success).data?.message
                Surface(
                    color = Color(0xFFD1FAE5),
                    shape = RoundedCornerShape(8.dp),
                    modifier = Modifier.fillMaxWidth()
                ) {
                    Text(
                        text = "✓ $msg",
                        color = Color(0xFF065F46),
                        fontSize = 11.sp,
                        fontWeight = FontWeight.Bold,
                        modifier = Modifier.padding(10.dp)
                    )
                }
            }

            Text(
                text = "Submitted Insurance Claims Records",
                fontSize = 16.sp,
                fontWeight = FontWeight.Bold,
                color = Color(0xFF0F172A)
            )

            when (claimsState) {
                is NetworkResult.Loading -> {
                    Box(modifier = Modifier.fillMaxWidth().height(200.dp), contentAlignment = Alignment.Center) {
                        CircularProgressIndicator(color = Color(0xFF0F172A))
                    }
                }
                is NetworkResult.Error -> {
                    Text(text = claimsState.message ?: "Unable to load claims.", color = Color.Red, fontSize = 12.sp)
                }
                is NetworkResult.Success -> {
                    val claims = (claimsState as NetworkResult.Success).data ?: emptyList()
                    LazyColumn(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                        items(claims) { claim ->
                            OfficerClaimRowCard(
                                claim = claim,
                                onInspect = { onNavigateToInspection(claim.claimId) },
                                onCall = {
                                    activeCallClaimId = claim.claimId
                                    ivrViewModel.initiateIVRCall(claim.claimId)
                                }
                            )
                        }
                    }
                }
            }
        }
    }
}

@Composable
fun StatBox(title: String, value: String, color: Color, modifier: Modifier = Modifier) {
    Card(
        modifier = modifier,
        shape = RoundedCornerShape(12.dp),
        colors = CardDefaults.cardColors(containerColor = Color.White),
        elevation = CardDefaults.cardElevation(defaultElevation = 2.dp)
    ) {
        Column(modifier = Modifier.padding(10.dp), horizontalAlignment = Alignment.CenterHorizontally) {
            Text(text = title, fontSize = 10.sp, color = Color.Gray)
            Text(text = value, fontSize = 18.sp, fontWeight = FontWeight.Bold, color = color)
        }
    }
}

@Composable
fun OfficerClaimRowCard(
    claim: ClaimResponse,
    onInspect: () -> Unit,
    onCall: () -> Unit
) {
    Card(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(12.dp),
        colors = CardDefaults.cardColors(containerColor = Color.White),
        elevation = CardDefaults.cardElevation(defaultElevation = 2.dp)
    ) {
        Column(modifier = Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Row(horizontalArrangement = Arrangement.SpaceBetween, modifier = Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                Text(text = claim.claimId, fontWeight = FontWeight.ExtraBold, fontSize = 15.sp, color = Color(0xFF0F172A))
                StatusBadge(status = claim.status)
            }

            Text(
                text = "Farmer: ${claim.farmer?.name ?: claim.farmerId} • Crop: ${claim.crop} (${claim.cultivatedAreaAcres} Acres)",
                fontSize = 12.sp,
                color = Color(0xFF334155)
            )

            Row(horizontalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.fillMaxWidth()) {
                Button(
                    onClick = onCall,
                    shape = RoundedCornerShape(8.dp),
                    colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF047857)),
                    modifier = Modifier.weight(1f)
                ) {
                    Icon(imageVector = Icons.Default.Phone, contentDescription = null, modifier = Modifier.size(14.dp))
                    Spacer(modifier = Modifier.width(4.dp))
                    Text(text = "Call", fontSize = 11.sp)
                }

                Button(
                    onClick = onInspect,
                    shape = RoundedCornerShape(8.dp),
                    colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF0F172A)),
                    modifier = Modifier.weight(1f)
                ) {
                    Icon(imageVector = Icons.Default.Search, contentDescription = null, modifier = Modifier.size(14.dp))
                    Spacer(modifier = Modifier.width(4.dp))
                    Text(text = "Inspect", fontSize = 11.sp)
                }
            }
        }
    }
}
