package com.cropguard.ai.ui.screens.ivr

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.grid.GridCells
import androidx.compose.foundation.lazy.grid.LazyVerticalGrid
import androidx.compose.foundation.lazy.grid.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowBack
import androidx.compose.material.icons.filled.Phone
import androidx.compose.material.icons.filled.PhoneOff
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.cropguard.ai.data.api.NetworkResult
import com.cropguard.ai.viewmodel.IvrViewModel

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun IVRSimulatorScreen(
    ivrViewModel: IvrViewModel,
    onNavigateBack: () -> Unit
) {
    var phoneInput by remember { mutableStateOf("9876543210") }
    var sessionId by remember { mutableStateOf<String?>(null) }
    var screenMessage by remember { mutableStateOf("Press CALL to start simulated IVR toll-free line.") }
    var isInCall by remember { mutableStateOf(false) }

    val ivrState by ivrViewModel.ivrSessionState.collectAsState()

    LaunchedEffect(ivrState) {
        if (ivrState is NetworkResult.Success) {
            val res = (ivrState as NetworkResult.Success).data
            if (res != null) {
                sessionId = res.sessionId
                screenMessage = res.message
                if (res.sessionState == "COMPLETED") {
                    isInCall = false
                }
            }
        }
    }

    val keypadDigits = listOf("1", "2", "3", "4", "5", "6", "7", "8", "9", "*", "0", "#")

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("IVR Feature Phone Simulator", fontSize = 16.sp, fontWeight = FontWeight.Bold) },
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
                .background(Color(0xFF0F172A))
                .padding(20.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(16.dp)
        ) {
            // LCD Screen Display
            Card(
                modifier = Modifier
                    .fillMaxWidth()
                    .height(160.dp),
                shape = RoundedCornerShape(16.dp),
                colors = CardDefaults.cardColors(containerColor = Color(0xFF022C22))
            ) {
                Column(
                    modifier = Modifier
                        .padding(16.dp)
                        .fillMaxSize(),
                    verticalArrangement = Arrangement.SpaceBetween
                ) {
                    Row(horizontalArrangement = Arrangement.SpaceBetween, modifier = Modifier.fillMaxWidth()) {
                        Text(text = "TOLL-FREE: 1800-180-2767", fontSize = 10.sp, color = Color(0xFF34D399), fontFamily = FontFamily.Monospace)
                        Text(text = if (isInCall) "IN CALL" else "READY", fontSize = 10.sp, color = if (isInCall) Color(0xFF34D399) else Color.Gray, fontWeight = FontWeight.Bold)
                    }

                    Text(text = screenMessage, fontSize = 13.sp, color = Color(0xFFA7F3D0), fontFamily = FontFamily.Monospace)
                    Text(text = "Caller: $phoneInput", fontSize = 10.sp, color = Color(0xFF059669), fontFamily = FontFamily.Monospace)
                }
            }

            // Dial / End Buttons
            Row(horizontalArrangement = Arrangement.spacedBy(12.dp), modifier = Modifier.fillMaxWidth()) {
                if (!isInCall) {
                    Button(
                        onClick = {
                            isInCall = true
                            ivrViewModel.sendIVRInput(phoneInput, "", null)
                        },
                        modifier = Modifier.weight(1f).height(48.dp),
                        shape = RoundedCornerShape(12.dp),
                        colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF047857))
                    ) {
                        Icon(imageVector = Icons.Default.Phone, contentDescription = null)
                        Spacer(modifier = Modifier.width(6.dp))
                        Text(text = "DIAL IVR CALL", fontWeight = FontWeight.Bold, fontSize = 12.sp)
                    }
                } else {
                    Button(
                        onClick = {
                            isInCall = false
                            screenMessage = "Call ended. Thank you for using IVR service."
                        },
                        modifier = Modifier.weight(1f).height(48.dp),
                        shape = RoundedCornerShape(12.dp),
                        colors = ButtonDefaults.buttonColors(containerColor = Color(0xFFB91C1C))
                    ) {
                        Icon(imageVector = Icons.Default.PhoneOff, contentDescription = null)
                        Spacer(modifier = Modifier.width(6.dp))
                        Text(text = "END CALL", fontWeight = FontWeight.Bold, fontSize = 12.sp)
                    }
                }
            }

            // Keypad Grid 3x4
            LazyVerticalGrid(
                columns = GridCells.Fixed(3),
                horizontalArrangement = Arrangement.spacedBy(10.dp),
                verticalArrangement = Arrangement.spacedBy(10.dp),
                modifier = Modifier.fillMaxWidth()
            ) {
                items(keypadDigits) { digit ->
                    Button(
                        onClick = {
                            if (isInCall) {
                                ivrViewModel.sendIVRInput(phoneInput, digit, sessionId)
                            }
                        },
                        enabled = isInCall,
                        shape = RoundedCornerShape(12.dp),
                        colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF1E293B)),
                        modifier = Modifier.height(56.dp)
                    ) {
                        Text(text = digit, fontSize = 20.sp, fontWeight = FontWeight.Bold, color = Color.White, fontFamily = FontFamily.Monospace)
                    }
                }
            }
        }
    }
}
