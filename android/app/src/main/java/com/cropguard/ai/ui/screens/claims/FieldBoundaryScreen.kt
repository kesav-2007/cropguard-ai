package com.cropguard.ai.ui.screens.claims

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowBack
import androidx.compose.material.icons.filled.Check
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.cropguard.ai.data.api.NetworkResult
import com.cropguard.ai.data.model.GeoJsonPolygon
import com.cropguard.ai.viewmodel.ClaimViewModel

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun FieldBoundaryScreen(
    claimId: String,
    claimViewModel: ClaimViewModel,
    onNavigateBack: () -> Unit
) {
    val fieldBoundaryState by claimViewModel.fieldBoundary.collectAsState()

    var lon1 by remember { mutableStateOf("81.0945") }
    var lat1 by remember { mutableStateOf("16.7102") }

    var lon2 by remember { mutableStateOf("81.0960") }
    var lat2 by remember { mutableStateOf("16.7103") }

    var lon3 by remember { mutableStateOf("81.0958") }
    var lat3 by remember { mutableStateOf("16.7112") }

    var lon4 by remember { mutableStateOf("81.0942") }
    var lat4 by remember { mutableStateOf("16.7110") }

    var areaAcresInput by remember { mutableStateOf("4.1") }

    LaunchedEffect(claimId) {
        claimViewModel.loadClaimDetails(claimId)
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("GIS Field Boundary Polygon: $claimId", fontSize = 15.sp, fontWeight = FontWeight.Bold) },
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
            Text(text = "Define Agricultural Field Boundary Vertices", fontSize = 15.sp, fontWeight = FontWeight.Bold, color = Color(0xFF0F172A))
            Text(
                text = "Note: GeoJSON coordinate ordering requires [longitude, latitude]. The boundary ring closes automatically.",
                fontSize = 11.sp,
                color = Color(0xFF64748B)
            )

            // Vertex Inputs
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(12.dp),
                colors = CardDefaults.cardColors(containerColor = Color.White)
            ) {
                Column(modifier = Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text(text = "Vertex 1 (SW Corner)", fontSize = 12.sp, fontWeight = FontWeight.Bold)
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        OutlinedTextField(value = lon1, onValueChange = { lon1 = it }, label = { Text("Longitude") }, modifier = Modifier.weight(1f))
                        OutlinedTextField(value = lat1, onValueChange = { lat1 = it }, label = { Text("Latitude") }, modifier = Modifier.weight(1f))
                    }

                    Text(text = "Vertex 2 (SE Corner)", fontSize = 12.sp, fontWeight = FontWeight.Bold)
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        OutlinedTextField(value = lon2, onValueChange = { lon2 = it }, label = { Text("Longitude") }, modifier = Modifier.weight(1f))
                        OutlinedTextField(value = lat2, onValueChange = { lat2 = it }, label = { Text("Latitude") }, modifier = Modifier.weight(1f))
                    }

                    Text(text = "Vertex 3 (NE Corner)", fontSize = 12.sp, fontWeight = FontWeight.Bold)
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        OutlinedTextField(value = lon3, onValueChange = { lon3 = it }, label = { Text("Longitude") }, modifier = Modifier.weight(1f))
                        OutlinedTextField(value = lat3, onValueChange = { lat3 = it }, label = { Text("Latitude") }, modifier = Modifier.weight(1f))
                    }

                    Text(text = "Vertex 4 (NW Corner)", fontSize = 12.sp, fontWeight = FontWeight.Bold)
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        OutlinedTextField(value = lon4, onValueChange = { lon4 = it }, label = { Text("Longitude") }, modifier = Modifier.weight(1f))
                        OutlinedTextField(value = lat4, onValueChange = { lat4 = it }, label = { Text("Latitude") }, modifier = Modifier.weight(1f))
                    }

                    OutlinedTextField(
                        value = areaAcresInput,
                        onValueChange = { areaAcresInput = it },
                        label = { Text("Calculated Field Area (Acres)") },
                        modifier = Modifier.fillMaxWidth()
                    )
                }
            }

            Button(
                onClick = {
                    val p1 = listOf(lon1.toDoubleOrNull() ?: 81.0945, lat1.toDoubleOrNull() ?: 16.7102)
                    val p2 = listOf(lon2.toDoubleOrNull() ?: 81.0960, lat2.toDoubleOrNull() ?: 16.7103)
                    val p3 = listOf(lon3.toDoubleOrNull() ?: 81.0958, lat3.toDoubleOrNull() ?: 16.7112)
                    val p4 = listOf(lon4.toDoubleOrNull() ?: 81.0942, lat4.toDoubleOrNull() ?: 16.7110)
                    val ring = listOf(p1, p2, p3, p4, p1)

                    val polygon = GeoJsonPolygon(type = "Polygon", coordinates = listOf(ring))
                    val area = areaAcresInput.toDoubleOrNull() ?: 4.1

                    claimViewModel.saveFieldBoundary(claimId, polygon, area)
                },
                modifier = Modifier.fillMaxWidth().height(48.dp),
                shape = RoundedCornerShape(12.dp),
                colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF047857))
            ) {
                Icon(imageVector = Icons.Default.Check, contentDescription = null)
                Spacer(modifier = Modifier.width(6.dp))
                Text(text = "Save GeoJSON Polygon to Backend", fontWeight = FontWeight.Bold)
            }

            if (fieldBoundaryState is NetworkResult.Success) {
                val boundary = (fieldBoundaryState as NetworkResult.Success).data
                Card(
                    modifier = Modifier.fillMaxWidth(),
                    colors = CardDefaults.cardColors(containerColor = Color(0xFFD1FAE5))
                ) {
                    Column(modifier = Modifier.padding(12.dp)) {
                        Text(text = "✓ GIS Boundary Polygon Saved!", fontWeight = FontWeight.Bold, color = Color(0xFF065F46))
                        Text(text = "Area: ${boundary?.areaAcres ?: 4.1} Acres", fontSize = 12.sp, color = Color(0xFF047857))
                        Text(text = "Centroid: Lat ${boundary?.centroidLat ?: 16.7107}, Lon ${boundary?.centroidLon ?: 81.0952}", fontSize = 11.sp, color = Color(0xFF047857))
                    }
                }
            }
        }
    }
}
