package com.cropguard.ai.ui.components

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Check
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

@Composable
fun ClaimTimeline(currentStatus: String, modifier: Modifier = Modifier) {
    val steps = listOf(
        "REGISTERED",
        "UNDER_REVIEW",
        "SATELLITE_ANALYSIS",
        "DRONE_VERIFICATION",
        "AI_ASSESSMENT",
        "OFFICER_REVIEW",
        if (currentStatus == "REJECTED") "REJECTED" else "APPROVED"
    )

    val currentStepIndex = when (currentStatus.uppercase()) {
        "REGISTERED" -> 0
        "UNDER_REVIEW" -> 1
        "SATELLITE_ANALYSIS" -> 2
        "DRONE_VERIFICATION", "DRONE_IN_PROGRESS" -> 3
        "AI_ASSESSMENT", "COMBINED_EVIDENCE" -> 4
        "OFFICER_REVIEW" -> 5
        "APPROVED", "OFFICER_APPROVED", "REJECTED" -> 6
        else -> 1
    }

    Column(modifier = modifier.fillMaxWidth()) {
        Text(
            text = "Claim Verification Lifecycle Stage",
            style = MaterialTheme.typography.titleMedium,
            fontWeight = FontWeight.Bold,
            modifier = Modifier.padding(bottom = 12.dp)
        )

        steps.forEachIndexed { index, step ->
            val isCompleted = index <= currentStepIndex
            val isCurrent = index == currentStepIndex

            Row(
                verticalAlignment = Alignment.CenterVertically,
                modifier = Modifier.padding(vertical = 4.dp)
            ) {
                Box(
                    modifier = Modifier
                        .size(24.dp)
                        .background(
                            color = when {
                                isCompleted -> Color(0xFF047857)
                                isCurrent -> Color(0xFFD97706)
                                else -> Color(0xFFCBD5E1)
                            },
                            shape = CircleShape
                        ),
                    contentAlignment = Alignment.Center
                ) {
                    if (isCompleted) {
                        Icon(
                            imageVector = Icons.Default.Check,
                            contentDescription = null,
                            tint = Color.White,
                            modifier = Modifier.size(14.dp)
                        )
                    } else {
                        Text(
                            text = "${index + 1}",
                            color = Color.White,
                            fontSize = 10.sp,
                            fontWeight = FontWeight.Bold
                        )
                    }
                }

                Spacer(modifier = Modifier.width(12.dp))

                Text(
                    text = step.replace("_", " "),
                    fontSize = 13.sp,
                    fontWeight = if (isCurrent) FontWeight.ExtraBold else FontWeight.Medium,
                    color = if (isCompleted) Color(0xFF0F172A) else Color(0xFF64748B)
                )
            }
        }
    }
}
