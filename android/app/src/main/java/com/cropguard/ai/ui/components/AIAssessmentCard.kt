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
import com.cropguard.ai.data.model.AIAssessmentResponse

@Composable
fun AIAssessmentCard(ai: AIAssessmentResponse, modifier: Modifier = Modifier) {
    Card(
        modifier = modifier.fillMaxWidth(),
        shape = RoundedCornerShape(16.dp),
        colors = CardDefaults.cardColors(containerColor = Color(0xFFFAF5FF)),
        elevation = CardDefaults.cardElevation(defaultElevation = 2.dp)
    ) {
        Column(modifier = Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
            Row(horizontalArrangement = Arrangement.SpaceBetween, modifier = Modifier.fillMaxWidth()) {
                Text(
                    text = "Gemini Multi-Source AI Assessment",
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.ExtraBold,
                    color = Color(0xFF6B21A8)
                )
                Text(
                    text = "Model: ${ai.model}",
                    fontSize = 10.sp,
                    color = Color(0xFF7E22CE),
                    fontWeight = FontWeight.Medium
                )
            }

            Row(horizontalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.fillMaxWidth()) {
                Box(
                    modifier = Modifier
                        .weight(1f)
                        .background(Color(0xFFF3E8FF), shape = RoundedCornerShape(8.dp))
                        .padding(8.dp)
                ) {
                    Column {
                        Text(text = "Severity", fontSize = 10.sp, color = Color(0xFF6B21A8))
                        Text(text = ai.severity, fontSize = 14.sp, fontWeight = FontWeight.Bold, color = Color(0xFF581C87))
                    }
                }
                Box(
                    modifier = Modifier
                        .weight(1f)
                        .background(Color(0xFFF3E8FF), shape = RoundedCornerShape(8.dp))
                        .padding(8.dp)
                ) {
                    Column {
                        Text(text = "Consistency", fontSize = 10.sp, color = Color(0xFF6B21A8))
                        Text(text = ai.consistency, fontSize = 14.sp, fontWeight = FontWeight.Bold, color = Color(0xFF581C87))
                    }
                }
                Box(
                    modifier = Modifier
                        .weight(1f)
                        .background(Color(0xFFF3E8FF), shape = RoundedCornerShape(8.dp))
                        .padding(8.dp)
                ) {
                    Column {
                        Text(text = "Confidence", fontSize = 10.sp, color = Color(0xFF6B21A8))
                        Text(text = "${(ai.confidence * 100).toInt()}%", fontSize = 14.sp, fontWeight = FontWeight.Bold, color = Color(0xFF581C87))
                    }
                }
            }

            Text(text = "Recommended Action: ${ai.recommendedAction.replace("_", " ")}", fontWeight = FontWeight.Bold, fontSize = 12.sp, color = Color(0xFF4C1D95))

            if (ai.evidenceSummary.isNotEmpty()) {
                Text(text = "Evidence Summary:", fontSize = 11.sp, fontWeight = FontWeight.SemiBold, color = Color(0xFF581C87))
                ai.evidenceSummary.forEach { item ->
                    Text(text = "• $item", fontSize = 11.sp, color = Color(0xFF3B0764))
                }
            }

            Box(
                modifier = Modifier
                    .fillMaxWidth()
                    .background(Color(0xFFEDE9FE), shape = RoundedCornerShape(8.dp))
                    .padding(8.dp)
            ) {
                Text(
                    text = "⚠️ AI-Assisted Assessment — Human Review Required by Insurance Officer",
                    fontSize = 10.sp,
                    fontWeight = FontWeight.Bold,
                    color = Color(0xFF6D28D9)
                )
            }
        }
    }
}
