package com.cropguard.ai.ui.screens.claims

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowBack
import androidx.compose.material.icons.filled.Phone
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.cropguard.ai.data.api.NetworkResult
import com.cropguard.ai.ui.components.AIAssessmentCard
import com.cropguard.ai.ui.components.ClaimTimeline
import com.cropguard.ai.ui.components.EvidenceCard
import com.cropguard.ai.ui.components.StatusBadge
import com.cropguard.ai.viewmodel.ClaimViewModel
import com.cropguard.ai.viewmodel.IvrViewModel

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun ClaimDetailsScreen(
    claimId: String,
    claimViewModel: ClaimViewModel,
    ivrViewModel: IvrViewModel,
    onNavigateBack: () -> Unit,
    onNavigateToFieldBoundary: (claimId: String) -> Unit
) {
    val currentClaimState by claimViewModel.currentClaim.collectAsState()
    val evidenceState by claimViewModel.claimEvidence.collectAsState()
    val aiState by claimViewModel.aiAssessment.collectAsState()
    val callState by ivrViewModel.callState.collectAsState()

    LaunchedEffect(claimId) {
        claimViewModel.loadClaimDetails(claimId)
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Claim File: $claimId", fontSize = 16.sp, fontWeight = FontWeight.Bold) },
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
            verticalArrangement = Arrangement.spacedBy(16.dp)
        ) {
            when (currentClaimState) {
                is NetworkResult.Loading -> {
                    Box(modifier = Modifier.fillMaxWidth().height(200.dp), contentAlignment = Alignment.Center) {
                        CircularProgressIndicator(color = Color(0xFF047857))
                    }
                }
                is NetworkResult.Error -> {
                    Text(
                        text = currentClaimState.message ?: "Unable to load claim details.",
                        color = Color.Red,
                        fontSize = 13.sp
                    )
                }
                is NetworkResult.Success -> {
                    val claim = (currentClaimState as NetworkResult.Success).data!!

                    // Claim Status Header Card
                    Card(
                        modifier = Modifier.fillMaxWidth(),
                        shape = RoundedCornerShape(16.dp),
                        colors = CardDefaults.cardColors(containerColor = Color.White),
                        elevation = CardDefaults.cardElevation(defaultElevation = 2.dp)
                    ) {
                        Column(modifier = Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                            Row(
                                modifier = Modifier.fillMaxWidth(),
                                horizontalArrangement = Arrangement.SpaceBetween,
                                verticalAlignment = Alignment.CenterVertically
                            ) {
                                Text(text = claim.claimId, fontWeight = FontWeight.ExtraBold, fontSize = 20.sp, color = Color(0xFF0F172A))
                                StatusBadge(status = claim.status)
                            }

                            Divider(color = Color(0xFFF1F5F9))

                            Row(horizontalArrangement = Arrangement.SpaceBetween, modifier = Modifier.fillMaxWidth()) {
                                Column {
                                    Text(text = "Farmer Name", fontSize = 11.sp, color = Color.Gray)
                                    Text(text = claim.farmer?.name ?: "Ravi Kumar", fontWeight = FontWeight.Bold, fontSize = 13.sp)
                                }
                                Column {
                                    Text(text = "Farmer ID", fontSize = 11.sp, color = Color.Gray)
                                    Text(text = claim.farmerId, fontWeight = FontWeight.Bold, fontSize = 13.sp)
                                }
                            }

                            Row(horizontalArrangement = Arrangement.SpaceBetween, modifier = Modifier.fillMaxWidth()) {
                                Column {
                                    Text(text = "Crop Type", fontSize = 11.sp, color = Color.Gray)
                                    Text(text = claim.crop, fontWeight = FontWeight.Bold, fontSize = 13.sp)
                                }
                                Column {
                                    Text(text = "Cultivated Area", fontSize = 11.sp, color = Color.Gray)
                                    Text(text = "${claim.cultivatedAreaAcres} Acres", fontWeight = FontWeight.Bold, fontSize = 13.sp)
                                }
                                Column {
                                    Text(text = "Damage Cause", fontSize = 11.sp, color = Color.Gray)
                                    Text(text = claim.damageType, fontWeight = FontWeight.Bold, fontSize = 13.sp, color = Color(0xFFB91C1C))
                                }
                            }

                            // Call Farmer Action Button
                            Button(
                                onClick = { ivrViewModel.initiateIVRCall(claim.claimId) },
                                enabled = callState !is NetworkResult.Loading,
                                modifier = Modifier.fillMaxWidth(),
                                shape = RoundedCornerShape(12.dp),
                                colors = ButtonDefaults.buttonColors(
                                    containerColor = if (callState is NetworkResult.Success) Color(0xFF065F46) else Color(0xFF047857)
                                )
                            ) {
                                Icon(imageVector = Icons.Default.Phone, contentDescription = null, modifier = Modifier.size(16.dp))
                                Spacer(modifier = Modifier.width(6.dp))
                                Text(
                                    text = when (callState) {
                                        is NetworkResult.Loading -> "Calling..."
                                        is NetworkResult.Success -> "✓ Call Initiated"
                                        is NetworkResult.Error -> "⚠ Call Failed"
                                        else -> "📞 Call Farmer (Automated IVR Status)"
                                    },
                                    fontSize = 12.sp,
                                    fontWeight = FontWeight.Bold
                                )
                            }

                            if (callState is NetworkResult.Success) {
                                val callMsg = (callState as NetworkResult.Success).data?.message
                                Text(
                                    text = callMsg ?: "Voice call queued successfully.",
                                    fontSize = 11.sp,
                                    color = Color(0xFF047857),
                                    fontWeight = FontWeight.SemiBold
                                )
                            }
                        }
                    }

                    // Visual Timeline
                    Card(
                        modifier = Modifier.fillMaxWidth(),
                        shape = RoundedCornerShape(16.dp),
                        colors = CardDefaults.cardColors(containerColor = Color.White),
                        elevation = CardDefaults.cardElevation(defaultElevation = 2.dp)
                    ) {
                        Box(modifier = Modifier.padding(16.dp)) {
                            ClaimTimeline(currentStatus = claim.status)
                        }
                    }

                    // Satellite Evidence Card
                    if (evidenceState is NetworkResult.Success) {
                        EvidenceCard(evidence = (evidenceState as NetworkResult.Success).data!!)
                    }

                    // Gemini AI Risk Assessment Card
                    if (aiState is NetworkResult.Success) {
                        AIAssessmentCard(ai = (aiState as NetworkResult.Success).data!!)
                    }
                }
            }
        }
    }
}
