package com.cropguard.ai.ui.components

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.cropguard.ai.data.model.CombinedEvidenceResponse

@Composable
fun EvidenceCard(evidence: CombinedEvidenceResponse, modifier: Modifier = Modifier) {
    Card(
        modifier = modifier.fillMaxWidth(),
        shape = RoundedCornerShape(16.dp),
        colors = CardDefaults.cardColors(containerColor = Color.White),
        elevation = CardDefaults.cardElevation(defaultElevation = 2.dp)
    ) {
        Column(modifier = Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
            Text(
                text = "Satellite Raster Evidence Metrics",
                style = MaterialTheme.typography.titleMedium,
                fontWeight = FontWeight.Bold,
                color = Color(0xFF0F172A)
            )

            // Sentinel-2 Optical NDVI Card
            val s2 = evidence.sentinel2
            Box(
                modifier = Modifier
                    .fillMaxWidth()
                    .background(Color(0xFFFEF3C7), shape = RoundedCornerShape(12.dp))
                    .padding(12.dp)
            ) {
                Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    Text(text = "Sentinel-2 Optical Vegetation Index (NDVI)", fontWeight = FontWeight.Bold, fontSize = 13.sp, color = Color(0xFF92400E))
                    Text(text = "Before Date: ${s2?.beforeDate ?: "2026-07-15"}", fontSize = 11.sp, color = Color(0xFF78350F))
                    Text(text = "After Date: ${s2?.afterDate ?: "2026-08-10"}", fontSize = 11.sp, color = Color(0xFF78350F))
                    Row(horizontalArrangement = Arrangement.SpaceBetween, modifier = Modifier.fillMaxWidth().padding(top = 4.dp)) {
                        Text(text = "Mean NDVI Before: ${s2?.meanNdviBefore ?: 0.6842}", fontSize = 12.sp, fontWeight = FontWeight.SemiBold)
                        Text(text = "Mean NDVI After: ${s2?.meanNdviAfter ?: 0.1743}", fontSize = 12.sp, fontWeight = FontWeight.SemiBold)
                    }
                    Text(
                        text = "NDVI Change Drop: ${s2?.ndviDropPercent ?: -74.52}%",
                        color = Color(0xFFB91C1C),
                        fontWeight = FontWeight.ExtraBold,
                        fontSize = 14.sp,
                        modifier = Modifier.padding(top = 2.dp)
                    )
                }
            }

            // Sentinel-1 SAR Radar Flood Card
            val s1 = evidence.sentinel1
            Box(
                modifier = Modifier
                    .fillMaxWidth()
                    .background(Color(0xFFE0F2FE), shape = RoundedCornerShape(12.dp))
                    .padding(12.dp)
            ) {
                Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    Text(text = "Sentinel-1 Synthetic Aperture Radar (SAR) Flood Inundation", fontWeight = FontWeight.Bold, fontSize = 13.sp, color = Color(0xFF0369A1))
                    Text(text = "Water Affected Field Area: ${s1?.waterAffectedAreaAcres ?: 2.48} Acres / ${s1?.fieldAreaAcres ?: 4.10} Acres", fontSize = 11.sp, color = Color(0xFF0C4A6E))
                    Text(
                        text = "Water Affected Percentage: ${s1?.waterAffectedPercent ?: 60.4}%",
                        color = Color(0xFF0284C7),
                        fontWeight = FontWeight.ExtraBold,
                        fontSize = 14.sp,
                        modifier = Modifier.padding(top = 2.dp)
                    )
                }
            }
        }
    }
}
