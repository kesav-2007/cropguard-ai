package com.cropguard.ai.ui.components

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

@Composable
fun StatusBadge(status: String, modifier: Modifier = Modifier) {
    val (bgColor, textColor, label) = when (status.uppercase()) {
        "APPROVED", "OFFICER_APPROVED" -> Triple(Color(0xFFD1FAE5), Color(0xFF065F46), "APPROVED")
        "REJECTED" -> Triple(Color(0xFFFFE4E6), Color(0xFF9F1239), "REJECTED")
        "SATELLITE_ANALYSIS" -> Triple(Color(0xFFFEF3C7), Color(0xFF92400E), "SATELLITE DONE")
        "DRONE_VERIFICATION", "DRONE_IN_PROGRESS" -> Triple(Color(0xFFE0E7FF), Color(0xFF3730A3), "DRONE SURVEY")
        "OFFICER_REVIEW" -> Triple(Color(0xFFF3E8FF), Color(0xFF6B21A8), "OFFICER REVIEW")
        "COMBINED_EVIDENCE" -> Triple(Color(0xFFCCFBF1), Color(0xFF115E59), "EVIDENCE READY")
        else -> Triple(Color(0xFFF1F5F9), Color(0xFF475569), status.replace("_", " "))
    }

    Box(
        modifier = modifier
            .background(bgColor, shape = RoundedCornerShape(8.dp))
            .padding(horizontal = 8.dp, vertical = 4.dp)
    ) {
        Text(
            text = label,
            color = textColor,
            fontSize = 11.sp,
            fontWeight = FontWeight.Bold
        )
    }
}
