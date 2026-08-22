package com.cropguard.ai.ui.screens.officer

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowBack
import androidx.compose.material.icons.filled.CheckCircle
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
import com.cropguard.ai.ui.components.EvidenceCard
import com.cropguard.ai.ui.components.StatusBadge
import com.cropguard.ai.viewmodel.ClaimViewModel
import com.cropguard.ai.viewmodel.IvrViewModel
import com.cropguard.ai.viewmodel.OfficerViewModel

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun OfficerClaimInspectionScreen(
    claimId: String,
    claimViewModel: ClaimViewModel,
    officerViewModel: OfficerViewModel,
    ivrViewModel: IvrViewModel,
    onNavigateBack: () -> Unit,
    onNavigateToFieldBoundary: (claimId: String) -> Unit
) {
    val currentClaimState by claimViewModel.currentClaim.collectAsState()
    val evidenceState by claimViewModel.claimEvidence.collectAsState()
    val aiState by claimViewModel.aiAssessment.collectAsState()
    val callState by ivrViewModel.callState.collectAsState()
    val updateStatusResult by officerViewModel.updateStatusResult.collectAsState()

    var remarksInput by remember { mutableStateOf("Verified with Sentinel-1 SAR & Sentinel-2 spectral indices.") }

    LaunchedEffect(claimId) {
        claimViewModel.loadClaimDetails(claimId)
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Officer Inspection: $claimId", fontSize = 16.sp, fontWeight = FontWeight.Bold) },
                navigationIcon = {
                    IconButton(onClick = onNavigateBack) {
                        Icon(imageVector = Icons.Default.ArrowBack, contentDescription = "Back", tint = Color.White)
                    }
                },
                colors = TopAppBarDefaults.topAppBarColors(containerColor = Color(0xFF0F172A), titleContentColor = Color.White)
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
                        CircularProgressIndicator(color = Color(0xFF0F172A))
                    }
                }
                is NetworkResult.Error -> {
                    Text(text = currentClaimState.message ?: "Unable to load inspection data.", color = Color.Red, fontSize = 13.sp)
                }
                is NetworkResult.Success -> {
                    val claim = (currentClaimState as NetworkResult.Success).data!!

                    // 1 & 2: Farmer & Claim Header
                    Card(
                        modifier = Modifier.fillMaxWidth(),
                        shape = RoundedCornerShape(16.dp),
                        colors = CardDefaults.cardColors(containerColor = Color.White),
                        elevation = CardDefaults.cardElevation(defaultElevation = 2.dp)
                    ) {
                        Column(modifier = Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                            Row(horizontalArrangement = Arrangement.SpaceBetween, modifier = Modifier.fillMaxWidth()) {
                                Text(text = claim.claimId, fontWeight = FontWeight.ExtraBold, fontSize = 20.sp, color = Color(0xFF0F172A))
                                StatusBadge(status = claim.status)
                            }
                            Text(text = "Farmer: ${claim.farmer?.name ?: "Ravi Kumar"} (${claim.farmerId})", fontWeight = FontWeight.Bold, fontSize = 13.sp)
                            Text(text = "Crop: ${claim.crop} • Insured Area: ${claim.cultivatedAreaAcres} Acres", fontSize = 12.sp)
                            Text(text = "Damage Type: ${claim.damageType} • Occurred: ${claim.damageDate}", fontSize = 12.sp, color = Color(0xFFB91C1C))

                            Button(
                                onClick = { ivrViewModel.initiateIVRCall(claim.claimId) },
                                modifier = Modifier.fillMaxWidth().padding(top = 4.dp),
                                shape = RoundedCornerShape(10.dp),
                                colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF047857))
                            ) {
                                Icon(imageVector = Icons.Default.Phone, contentDescription = null, modifier = Modifier.size(16.dp))
                                Spacer(modifier = Modifier.width(6.dp))
                                Text(
                                    text = when (callState) {
                                        is NetworkResult.Loading -> "Calling..."
                                        is NetworkResult.Success -> "✓ Call Initiated"
                                        else -> "📞 Call Farmer (PSTN IVR Voice)"
                                    },
                                    fontSize = 12.sp,
                                    fontWeight = FontWeight.Bold
                                )
                            }
                        }
                    }

                    // 3: Field Boundary Trigger Button
                    Button(
                        onClick = { onNavigateToFieldBoundary(claim.claimId) },
                        modifier = Modifier.fillMaxWidth(),
                        shape = RoundedCornerShape(12.dp),
                        colors = ButtonDefaults.buttonColors(containerColor = Color(0xFFD97706))
                    ) {
                        Text(text = "🗺️ Inspect / Edit GIS Field Boundary Polygon", fontWeight = FontWeight.Bold, fontSize = 12.sp)
                    }

                    // 4 & 5: Satellite Evidence Metrics
                    if (evidenceState is NetworkResult.Success) {
                        EvidenceCard(evidence = (evidenceState as NetworkResult.Success).data!!)
                    }

                    // 7: Gemini AI Risk Assessment Report
                    if (aiState is NetworkResult.Success) {
                        AIAssessmentCard(ai = (aiState as NetworkResult.Success).data!!)
                    }

                    // 9: Officer Decision Control Card
                    Card(
                        modifier = Modifier.fillMaxWidth(),
                        shape = RoundedCornerShape(16.dp),
                        colors = CardDefaults.cardColors(containerColor = Color.White),
                        elevation = CardDefaults.cardElevation(defaultElevation = 2.dp)
                    ) {
                        Column(modifier = Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                            Text(text = "Officer Decision & Status Authorization", fontWeight = FontWeight.Bold, fontSize = 15.sp, color = Color(0xFF0F172A))

                            OutlinedTextField(
                                value = remarksInput,
                                onValueChange = { remarksInput = it },
                                label = { Text("Field Inspection Remarks") },
                                modifier = Modifier.fillMaxWidth(),
                                shape = RoundedCornerShape(12.dp)
                            )

                            Row(horizontalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.fillMaxWidth()) {
                                Button(
                                    onClick = { officerViewModel.updateClaimStatus(claim.claimId, "APPROVED", remarksInput) },
                                    modifier = Modifier.weight(1f),
                                    shape = RoundedCornerShape(10.dp),
                                    colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF047857))
                                ) {
                                    Icon(imageVector = Icons.Default.CheckCircle, contentDescription = null, modifier = Modifier.size(16.dp))
                                    Spacer(modifier = Modifier.width(4.dp))
                                    Text(text = "Approve", fontSize = 12.sp, fontWeight = FontWeight.Bold)
                                }

                                Button(
                                    onClick = { officerViewModel.updateClaimStatus(claim.claimId, "REJECTED", remarksInput) },
                                    modifier = Modifier.weight(1f),
                                    shape = RoundedCornerShape(10.dp),
                                    colors = ButtonDefaults.buttonColors(containerColor = Color(0xFFB91C1C))
                                ) {
                                    Text(text = "Reject", fontSize = 12.sp, fontWeight = FontWeight.Bold)
                                }
                            }

                            if (updateStatusResult is NetworkResult.Success) {
                                Text(
                                    text = "✓ Claim status updated to ${(updateStatusResult as NetworkResult.Success).data?.status}",
                                    color = Color(0xFF047857),
                                    fontWeight = FontWeight.Bold,
                                    fontSize = 12.sp
                                )
                            }
                        }
                    }
                }
            }
        }
    }
}
