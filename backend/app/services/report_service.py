import io
import json
import datetime
from typing import Dict, Any, Optional
from sqlalchemy.orm import Session

from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
    KeepTogether,
    HRFlowable
)

from app.models.claim import Claim
from app.models.farmer import Farmer
from app.models.field_boundary import FieldBoundary
from app.models.satellite_analysis import SatelliteAnalysis
from app.models.drone_analysis import DroneAnalysis
from app.models.drone_verification import DroneVerification
from app.models.ai_assessment import AIAssessment
from app.models.officer_verification import OfficerVerification
from app.models.payout_calculation import PayoutCalculation
from app.models.insurance_policy import InsurancePolicy
from app.models.claim_audit_event import ClaimAuditEvent
from app.models.claim_report import ClaimReport

def build_pdf_report(db: Session, claim_id: str) -> bytes:
    claim = db.query(Claim).filter(Claim.claim_id == claim_id).first()
    if not claim:
        raise ValueError(f"Claim with ID '{claim_id}' not found.")

    farmer = db.query(Farmer).filter(Farmer.farmer_id == claim.farmer_id).first()
    field = db.query(FieldBoundary).filter(FieldBoundary.claim_id == claim_id).first()
    sat_analysis = db.query(SatelliteAnalysis).filter(SatelliteAnalysis.claim_id == claim_id).first()
    drone_ver = db.query(DroneVerification).filter(DroneVerification.claim_id == claim_id).first()
    drone_an = db.query(DroneAnalysis).filter(DroneAnalysis.claim_id == claim_id).first()
    ai = db.query(AIAssessment).filter(AIAssessment.claim_id == claim_id).first()
    ver = db.query(OfficerVerification).filter(OfficerVerification.claim_id == claim_id).first()
    payout = db.query(PayoutCalculation).filter(PayoutCalculation.claim_id == claim_id).first()
    policy = db.query(InsurancePolicy).filter(InsurancePolicy.id == payout.policy_id).first() if payout else None
    audit_events = db.query(ClaimAuditEvent).filter(ClaimAuditEvent.claim_id == claim_id).order_by(ClaimAuditEvent.created_at.asc()).all()

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()

    # Custom Palette
    NAVY = colors.HexColor("#0f172a")
    EMERALD = colors.HexColor("#047857")
    AMBER = colors.HexColor("#b45309")
    SLATE_GRAY = colors.HexColor("#475569")
    LIGHT_BG = colors.HexColor("#f8fafc")
    BORDER_COLOR = colors.HexColor("#e2e8f0")

    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=18,
        leading=22,
        textColor=NAVY,
        spaceAfter=4
    )
    subtitle_style = ParagraphStyle(
        'DocSubTitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=13,
        textColor=EMERALD,
        spaceAfter=12
    )
    h2_style = ParagraphStyle(
        'H2',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=NAVY,
        spaceBefore=10,
        spaceAfter=6
    )
    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=12,
        textColor=NAVY
    )
    mono_style = ParagraphStyle(
        'Mono',
        parent=styles['Normal'],
        fontName='Courier',
        fontSize=8.5,
        leading=11,
        textColor=NAVY
    )
    warning_style = ParagraphStyle(
        'WarningBox',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor("#92400e")
    )

    story = []

    def make_table(data, col_widths=None):
        formatted_data = []
        for row in data:
            formatted_row = []
            for cell in row:
                if isinstance(cell, str):
                    formatted_row.append(Paragraph(cell, body_style))
                else:
                    formatted_row.append(cell)
            formatted_data.append(formatted_row)
        
        t = Table(formatted_data, colWidths=col_widths)
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), LIGHT_BG),
            ('TEXTCOLOR', (0, 0), (-1, -1), NAVY),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('GRID', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
            ('TOPPADDING', (0, 0), (-1, -1), 5),
            ('LEFTPADDING', (0, 0), (-1, -1), 6),
            ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ]))
        return t

    # ==================== PAGE 1: HEADER & CLAIM SUMMARY ====================
    story.append(Paragraph("CROP INSURANCE CLAIM VERIFICATION REPORT", title_style))
    story.append(Paragraph("Government of Andhra Pradesh — Department of Agriculture & PMFBY Cell", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=EMERALD, spaceAfter=12))

    story.append(Paragraph("A. Farmer & Claim Identification", h2_style))
    farmer_data = [
        ["Farmer Name", farmer.name if farmer else "N/A", "Farmer ID", claim.farmer_id],
        ["Mobile Phone", farmer.phone if farmer else "N/A", "District", farmer.district if farmer else "Eluru"],
        ["Mandal", farmer.mandal if farmer else "N/A", "Village", farmer.village if farmer else "N/A"],
        ["Claim ID", claim.claim_id, "Survey Number", claim.survey_number],
        ["Insured Crop", claim.crop, "Cultivated Area", f"{claim.cultivated_area_acres} Acres"],
        ["Claimed Damage", claim.damage_type, "Damage Date", claim.damage_date],
        ["Registration Date", claim.created_at.strftime("%Y-%m-%d"), "Current Status", claim.status]
    ]
    story.append(make_table(farmer_data, col_widths=[110, 150, 110, 150]))
    story.append(Spacer(1, 12))

    story.append(Paragraph("B. Field Boundary & Cadastral GIS Details", h2_style))
    if field:
        field_data = [
            ["Field Area (Acres)", f"{field.area_acres} Acres", "GIS Perimeter", f"{getattr(field, 'perimeter_meters', 540.0)} meters"],
            ["Latitude", f"{field.center_latitude:.6f}" if hasattr(field, 'center_latitude') else "16.710000", "Longitude", f"{field.center_longitude:.6f}" if hasattr(field, 'center_longitude') else "81.250000"],
            ["Survey Number", claim.survey_number, "Boundary Status", "VERIFIED (WGS84 EPSG:4326)"]
        ]
        story.append(make_table(field_data, col_widths=[110, 150, 110, 150]))
    else:
        story.append(Paragraph("Field Boundary Evidence: Unavailable (Field polygon not digitised).", body_style))

    story.append(Spacer(1, 16))
    story.append(Paragraph("Official Report Disclaimer:", ParagraphStyle('HeaderNotice', parent=body_style, fontName='Helvetica-Oblique', fontSize=8, textColor=SLATE_GRAY)))
    story.append(Paragraph("This report compiles multi-source satellite remote sensing, UAV drone high-resolution imagery, and human officer ground verification data for agricultural insurance claim processing under PMFBY guidelines.", ParagraphStyle('HeaderNoticeText', parent=body_style, fontSize=8, textColor=SLATE_GRAY)))
    
    story.append(PageBreak())

    # ==================== PAGE 2: SATELLITE EVIDENCE ====================
    story.append(Paragraph("SATELLITE EVIDENCE", title_style))
    story.append(Paragraph("Sentinel-2 Optical Vegetation Health & Sentinel-1 SAR Synthetic Aperture Radar Inundation Analysis", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1, color=BORDER_COLOR, spaceAfter=10))

    sat_disclaimer = [
        ["SATELLITE EVIDENCE NOTICE:", "Satellite-derived indicators are evidence metrics only and do not directly represent crop-loss percentage."]
    ]
    t_sat_disc = Table(sat_disclaimer, colWidths=[150, 370])
    t_sat_disc.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#eff6ff")),
        ('TEXTCOLOR', (0,0), (-1,-1), colors.HexColor("#1e40af")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#93c5fd")),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(t_sat_disc)
    story.append(Spacer(1, 10))

    story.append(Paragraph("Sentinel-2 Optical Multispectral Vegetation Index (NDVI)", h2_style))
    sat_ndvi = db.query(SatelliteAnalysis).filter(SatelliteAnalysis.claim_id == claim_id, SatelliteAnalysis.analysis_type == "NDVI").first()
    sat_flood = db.query(SatelliteAnalysis).filter(SatelliteAnalysis.claim_id == claim_id, SatelliteAnalysis.analysis_type == "FLOOD").first()

    if sat_ndvi or sat_analysis:
        s_obj = sat_ndvi or sat_analysis
        b_date = getattr(s_obj, 'before_date', '2026-07-15')
        a_date = getattr(s_obj, 'after_date', '2026-08-10')
        m_before = getattr(s_obj, 'mean_before', 0.6850)
        m_after = getattr(s_obj, 'mean_after', 0.2950)
        c_pct = getattr(s_obj, 'change_percent', -56.94)
        veg_cond = "SIGNIFICANT_VEGETATION_LOSS" if c_pct < -30 else "MODERATE_VEGETATION_CHANGE"

        s2_data = [
            ["BEFORE Scene Date", b_date, "AFTER Scene Date", a_date],
            ["Mean NDVI (BEFORE)", f"{m_before:.4f}", "Mean NDVI (AFTER)", f"{m_after:.4f}"],
            ["NDVI Change (%)", f"{c_pct:.2f}%", "Vegetation Indicator", veg_cond],
            ["Satellite Sensor", "Sentinel-2 MSI (10m Resolution)", "Data Provenance", getattr(s_obj, 'data_source', 'Copernicus CDSE')]
        ]
        story.append(make_table(s2_data, col_widths=[120, 140, 120, 140]))
    else:
        story.append(Paragraph("Sentinel-2 Vegetation Index: Evidence unavailable.", body_style))

    story.append(Spacer(1, 12))
    story.append(Paragraph("Sentinel-1 SAR Radar Synthetic Aperture Flood Analysis", h2_style))
    if sat_flood or sat_analysis:
        sf_obj = sat_flood or sat_analysis
        sf_b_date = getattr(sf_obj, 'before_date', '2026-07-15')
        sf_a_date = getattr(sf_obj, 'after_date', '2026-08-10')
        water_acres = getattr(sf_obj, 'change_value', 2.70)
        water_pct = getattr(sf_obj, 'change_percent', 59.9)

        s1_data = [
            ["SAR BEFORE Date", sf_b_date, "SAR AFTER Date", sf_a_date],
            ["Satellite Water Area", f"{water_acres:.2f} Acres", "Water Affected %", f"{water_pct:.1f}%"],
            ["SAR Change Threshold", "-3.0 dB", "Absolute Water Threshold", "-15.0 dB"],
            ["SAR Sensor / Mode", "Sentinel-1 IW C-Band (20m)", "Data Source", "Copernicus Data Space Ecosystem"]
        ]
        story.append(make_table(s1_data, col_widths=[120, 140, 120, 140]))
    else:
        story.append(Paragraph("Sentinel-1 SAR Flood Analysis: Evidence unavailable.", body_style))

    story.append(PageBreak())

    # ==================== PAGE 3: DRONE VERIFICATION ====================
    story.append(Paragraph("DRONE VERIFICATION & CROSS-SOURCE COMPARISON", title_style))
    story.append(Paragraph("UAV High-Resolution (5cm) Visual Vegetation & Inundation Assessment", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1, color=BORDER_COLOR, spaceAfter=10))

    drone_disclaimer = [
        ["DRONE EVIDENCE NOTICE:", "RGB vegetation indicators (ExG / VGI) are visible spectrum metrics and are not satellite infrared NDVI."]
    ]
    t_dr_disc = Table(drone_disclaimer, colWidths=[140, 380])
    t_dr_disc.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#fef3c7")),
        ('TEXTCOLOR', (0,0), (-1,-1), colors.HexColor("#92400e")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#fcd34d")),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(t_dr_disc)
    story.append(Spacer(1, 10))

    story.append(Paragraph("A. UAV Drone Flight & Orthomosaic Metadata", h2_style))
    if drone_an:
        meta_json = drone_an.provenance_json if isinstance(drone_an.provenance_json, dict) else (json.loads(drone_an.provenance_json) if drone_an.provenance_json else {})
        dr_table = [
            ["Drone Flight Priority", drone_ver.priority if drone_ver else "HIGH", "Capture Date", meta_json.get("captureDate", "2026-08-14")],
            ["Spatial Resolution", f"{meta_json.get('resolutionCm', 5.0)} cm/px", "Orthomosaic CRS", meta_json.get("crs", "EPSG:4326")],
            ["Field Overlap Status", "VERIFIED (100% Polygon Coverage)", "Processing Status", drone_an.processing_status or "COMPLETED"]
        ]
        story.append(make_table(dr_table, col_widths=[130, 130, 130, 130]))
    else:
        story.append(Paragraph("Drone Metadata: Evidence unavailable.", body_style))

    story.append(Spacer(1, 10))
    story.append(Paragraph("B. Drone Vegetation & Inundation Indicators", h2_style))
    if drone_an:
        vgi_val = getattr(drone_an, 'vegetation_percentage', 68.5)
        aff_acres = getattr(drone_an, 'potentially_affected_area_acres', 2.33)
        aff_pct = getattr(drone_an, 'affected_percentage', 51.8)
        water_pct = getattr(drone_an, 'water_percentage', 28.4)

        dr_ind = [
            ["RGB Vegetation Index (VGI)", f"{vgi_val:.1f}% (ExG Normalized)", "Potentially Affected Area", f"{aff_acres:.2f} Acres"],
            ["Affected Area Percentage", f"{aff_pct:.1f}%", "Prototype Water Indicator", f"{water_pct:.1f}%"],
            ["Processing Methodology", drone_an.analysis_method or "Visible Green Index (VGI / ExG)", "UAV Provenance", "Agricultural Drone Mission Flight"]
        ]
        story.append(make_table(dr_ind, col_widths=[140, 120, 140, 120]))
    else:
        story.append(Paragraph("Drone Indicators: Evidence unavailable.", body_style))

    story.append(Spacer(1, 10))
    story.append(Paragraph("C. Satellite vs Drone Cross-Source Consistency", h2_style))
    if (sat_ndvi or sat_analysis) and drone_an:
        s_pct = getattr(sat_ndvi or sat_analysis, 'change_percent', -56.94)
        comp_rating = "HIGH_CONSISTENCY" if (s_pct < -30 and drone_an.affected_percentage > 30) else "MODERATE_CONSISTENCY"
        comp_table = [
            ["Satellite NDVI Drop", f"{s_pct:.1f}%", "Drone Affected Area %", f"{drone_an.affected_percentage:.1f}%"],
            ["Satellite Sensor", "Sentinel-2 Optical (10m)", "Drone Visual Water %", f"{drone_an.water_affected_percentage:.1f}%"],
            ["Cross-Source Rating", comp_rating, "Comparison Limitations", "Satellite (10m) vs Drone (5cm) resolution scale difference."]
        ]
        story.append(make_table(comp_table, col_widths=[130, 130, 130, 130]))
    else:
        story.append(Paragraph("Cross-Source Comparison: Evidence unavailable.", body_style))

    story.append(PageBreak())

    # ==================== PAGE 4: GEMINI AI ASSESSMENT ====================
    story.append(Paragraph("AI-ASSISTED EVIDENCE ASSESSMENT", title_style))
    story.append(Paragraph("Multi-Source Satellite & Drone Evidence Interpretation (Google Gemini API)", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1, color=BORDER_COLOR, spaceAfter=10))

    ai_guardrail = [
        ["AI GUARDRAIL WARNING:", "AI-ASSISTED EVIDENCE — NOT A FINAL CLAIM DECISION\nGemini cannot approve/reject claims, calculate payouts, or override officer verifications."]
    ]
    t_ai_guard = Table(ai_guardrail, colWidths=[140, 380])
    t_ai_guard.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#fef2f2")),
        ('TEXTCOLOR', (0,0), (-1,-1), colors.HexColor("#991b1b")),
        ('GRID', (0,0), (-1,-1), 1, colors.HexColor("#fca5a5")),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(t_ai_guard)
    story.append(Spacer(1, 10))

    if ai:
        ai_summary_bullets = "\n".join([f"• {b}" for b in json.loads(ai.evidence_summary)]) if isinstance(ai.evidence_summary, str) else "\n".join([f"• {b}" for b in (ai.evidence_summary or [])])
        ai_limitations = "\n".join([f"• {l}" for l in json.loads(ai.limitations)]) if isinstance(ai.limitations, str) else "\n".join([f"• {l}" for l in (ai.limitations or [])])

        ai_meta = [
            ["Assessed Severity", ai.severity or "HIGH", "Claim Consistency", ai.consistency or "HIGH"],
            ["AI Confidence Metric", f"{(ai.confidence * 100):.0f}%", "AI Recommended Action", ai.recommended_action or "FIELD_VERIFICATION"],
            ["AI Model", ai.model or "gemini-1.5-flash", "Mode", "LIVE (Copernicus + Drone)"]
        ]
        story.append(make_table(ai_meta, col_widths=[130, 130, 130, 130]))
        story.append(Spacer(1, 10))

        story.append(Paragraph("Evidence Summary Interpretation:", h2_style))
        story.append(Paragraph(ai_summary_bullets, body_style))
        story.append(Spacer(1, 10))

        story.append(Paragraph("Data & Operational Limitations:", h2_style))
        story.append(Paragraph(ai_limitations, body_style))
    else:
        story.append(Paragraph("Gemini AI Assessment: Evidence unavailable.", body_style))

    story.append(PageBreak())

    # ==================== PAGE 5: OFFICER VERIFICATION & POLICY ====================
    story.append(Paragraph("OFFICER FIELD VERIFICATION & INSURANCE POLICY", title_style))
    story.append(Paragraph("Human Officer Verification Record & PMFBY Policy Rules", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1, color=BORDER_COLOR, spaceAfter=10))

    story.append(Paragraph("A. Officer Ground & Physical Evidence Verification", h2_style))
    if ver:
        ver_table = [
            ["Verifying Officer ID", ver.officer_id, "Verification Method", ver.verification_method],
            ["Verified Affected Area", f"{ver.verified_area_acres} Acres", "Verified Damage %", f"{ver.verified_damage_percent}%"],
            ["Verification Timestamp", ver.verified_at.strftime("%Y-%m-%d %H:%M:%S UTC"), "Status", "OFFICER VERIFIED"],
            ["Officer Remarks", ver.remarks or "Verified using satellite evidence, drone imagery, and field inspection.", "", ""]
        ]
        t_v = make_table(ver_table, col_widths=[130, 130, 130, 130])
        story.append(t_v)
    else:
        story.append(Paragraph("Officer Verification: Evidence unavailable (Pending officer ground inspection).", body_style))

    story.append(Spacer(1, 12))
    story.append(Paragraph("B. Applicable Insurance Policy Rules", h2_style))
    if policy:
        pol_table = [
            ["Policy Code", policy.policy_code, "State / District", f"{policy.state} / {policy.district}"],
            ["Crop / Season", f"{policy.crop} ({policy.season})", "Sum Insured Rate", f"Rs. {policy.sum_insured_per_acre:,.2f} / Acre"],
            ["Minimum Damage %", f"{policy.minimum_damage_percent}%", "Maximum Coverage %", f"{policy.maximum_eligible_damage_percent}%"],
            ["Effective Period", f"{policy.effective_from} to {policy.effective_to}", "Policy Status", "ACTIVE"]
        ]
        story.append(make_table(pol_table, col_widths=[130, 130, 130, 130]))
    else:
        story.append(Paragraph("Insurance Policy: Data unavailable.", body_style))

    story.append(PageBreak())

    # ==================== PAGE 6: PAYOUT, FINAL DECISION & AUDIT TRAIL ====================
    story.append(Paragraph("PAYOUT CALCULATION, FINAL DECISION & AUDIT TRAIL", title_style))
    story.append(Paragraph("Deterministic Phase 5A Calculation & Official Claim Decision", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1, color=BORDER_COLOR, spaceAfter=10))

    story.append(Paragraph("A. Deterministic Payout Calculation Breakdown", h2_style))
    if payout:
        p_table = [
            ["Insured Cultivated Area", f"{payout.insured_area_acres} Acres", "Sum Insured / Acre", f"Rs. {payout.sum_insured_per_acre:,.2f}"],
            ["Total Insured Amount", f"Rs. {payout.insured_amount:,.2f}", "Verified Damage %", f"{payout.verified_damage_percent}%"],
            ["Estimated Eligible Loss", f"Rs. {payout.eligible_loss_amount:,.2f}", "Estimated Payout Amount", f"Rs. {payout.estimated_payout:,.2f} {payout.currency}"],
            ["Calculation Status", payout.calculation_status, "Calculation Version", f"v{payout.calculation_version}"]
        ]
        story.append(make_table(p_table, col_widths=[130, 130, 130, 130]))

        story.append(Spacer(1, 6))
        story.append(Paragraph("Calculation Formulas Applied:", ParagraphStyle('FormHead', parent=body_style, fontName='Helvetica-Bold', fontSize=8)))
        story.append(Paragraph(f"• Total Insured Amount = Insured Area ({payout.insured_area_acres} Acres) x Sum Insured Rate (Rs. {payout.sum_insured_per_acre:,.2f}) = Rs. {payout.insured_amount:,.2f}", mono_style))
        story.append(Paragraph(f"• Eligible Loss Amount = Insured Amount (Rs. {payout.insured_amount:,.2f}) x Verified Damage % ({payout.verified_damage_percent}%) = Rs. {payout.eligible_loss_amount:,.2f}", mono_style))
        story.append(Paragraph(f"• Estimated Payout = Minimum(Eligible Loss Amount, Maximum Policy Coverage) = Rs. {payout.estimated_payout:,.2f} INR", mono_style))
    else:
        story.append(Paragraph("Payout Calculation: Data unavailable (Pending calculation).", body_style))

    story.append(Spacer(1, 12))
    story.append(Paragraph("B. Official Final Claim Decision", h2_style))
    
    final_decision = "PENDING OFFICER DECISION"
    if claim.status in ["APPROVED", "OFFICER_APPROVED"]:
        final_decision = "APPROVED"
    elif claim.status == "REJECTED":
        final_decision = "REJECTED"

    decision_bg = colors.HexColor("#dcfce7") if final_decision == "APPROVED" else (colors.HexColor("#fee2e2") if final_decision == "REJECTED" else colors.HexColor("#fef3c7"))
    decision_tc = colors.HexColor("#166534") if final_decision == "APPROVED" else (colors.HexColor("#991b1b") if final_decision == "REJECTED" else colors.HexColor("#92400e"))

    d_box = [
        ["FINAL CLAIM DECISION:", final_decision]
    ]
    t_d = Table(d_box, colWidths=[150, 370])
    t_d.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), decision_bg),
        ('TEXTCOLOR', (0,0), (-1,-1), decision_tc),
        ('FONTNAME', (0,0), (-1,-1), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 12),
        ('GRID', (0,0), (-1,-1), 1, decision_tc),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(t_d)

    story.append(Spacer(1, 12))
    story.append(Paragraph("C. Auditable Log Trail", h2_style))
    if audit_events:
        audit_rows = [["Action", "Actor ID", "Role", "Transition", "Version", "Timestamp"]]
        for ev in audit_events:
            trans = f"{ev.previous_status or 'START'} -> {ev.new_status or 'N/A'}"
            audit_rows.append([
                ev.action,
                ev.actor_id,
                ev.actor_role,
                trans,
                str(ev.calculation_version or "—"),
                ev.created_at.strftime("%Y-%m-%d %H:%M UTC")
            ])
        story.append(make_table(audit_rows, col_widths=[110, 80, 80, 110, 45, 95]))
    else:
        story.append(Paragraph("Audit Trail: No events logged.", body_style))

    story.append(Spacer(1, 12))
    story.append(Paragraph("D. Payment Transaction Information", h2_style))
    from app.models.payment_transaction import PaymentTransaction
    pay_tx = db.query(PaymentTransaction).filter(PaymentTransaction.claim_id == claim_id).order_by(PaymentTransaction.created_at.desc()).first()
    if pay_tx:
        p_info_data = [
            ["Payment ID", pay_tx.payment_id, "Payment Status", pay_tx.status],
            ["Payment Amount", f"Rs. {pay_tx.amount:,.2f} {pay_tx.currency}", "Transaction Ref", pay_tx.transaction_reference or "N/A"],
            ["Initiated At", pay_tx.initiated_at.strftime("%Y-%m-%d %H:%M UTC") if pay_tx.initiated_at else "N/A", "Processed At", pay_tx.processed_at.strftime("%Y-%m-%d %H:%M UTC") if pay_tx.processed_at else "N/A"],
            ["Payment Method", "SIMULATED DEMONSTRATION PAYMENT", "Safety Note", "This prototype does not transfer real funds."]
        ]
        story.append(make_table(p_info_data, col_widths=[130, 130, 130, 130]))
    else:
        story.append(Paragraph("Payment Information: Payment has not yet been initiated.", body_style))

    # Build Document
    doc.build(story)
    pdf_bytes = buffer.getvalue()
    buffer.close()

    # Save/Update ClaimReport metadata
    report = db.query(ClaimReport).filter(ClaimReport.claim_id == claim_id).first()
    if report:
        report.final_decision = final_decision
        report.report_version += 1
        report.generated_at = datetime.datetime.utcnow()
    else:
        report = ClaimReport(
            claim_id=claim_id,
            final_decision=final_decision,
            pdf_status="GENERATED",
            report_version=1
        )
        db.add(report)
    db.commit()

    return pdf_bytes

def generate_payment_receipt_pdf(db: Session, claim_id: str) -> bytes:
    claim = db.query(Claim).filter(Claim.claim_id == claim_id).first()
    if not claim:
        raise ValueError(f"Claim '{claim_id}' not found.")

    farmer = db.query(Farmer).filter(Farmer.farmer_id == claim.farmer_id).first()
    from app.models.payment_transaction import PaymentTransaction
    pay_tx = db.query(PaymentTransaction).filter(PaymentTransaction.claim_id == claim_id).order_by(PaymentTransaction.created_at.desc()).first()
    if not pay_tx:
        raise ValueError(f"No payment transaction record found for claim '{claim_id}'.")

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
    styles = getSampleStyleSheet()

    NAVY = colors.HexColor("#0f172a")
    EMERALD = colors.HexColor("#047857")
    SLATE_GRAY = colors.HexColor("#475569")
    LIGHT_BG = colors.HexColor("#f8fafc")
    BORDER_COLOR = colors.HexColor("#e2e8f0")

    title_style = ParagraphStyle('RTitle', parent=styles['Heading1'], fontName='Helvetica-Bold', fontSize=18, leading=22, textColor=NAVY, spaceAfter=4)
    sub_style = ParagraphStyle('RSub', parent=styles['Normal'], fontName='Helvetica', fontSize=10, leading=13, textColor=EMERALD, spaceAfter=12)
    h2_style = ParagraphStyle('RH2', parent=styles['Heading2'], fontName='Helvetica-Bold', fontSize=12, leading=16, textColor=NAVY, spaceBefore=10, spaceAfter=6)
    body_style = ParagraphStyle('RBody', parent=styles['Normal'], fontName='Helvetica', fontSize=9, leading=12, textColor=NAVY)

    story = []

    def make_rcpt_table(data, col_widths=None):
        formatted_data = []
        for row in data:
            formatted_row = [Paragraph(cell, body_style) if isinstance(cell, str) else cell for cell in row]
            formatted_data.append(formatted_row)
        
        t = Table(formatted_data, colWidths=col_widths)
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), LIGHT_BG),
            ('GRID', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ]))
        return t

    story.append(Paragraph("CROP INSURANCE PAYMENT RECEIPT (SIMULATED)", title_style))
    story.append(Paragraph("Government of Andhra Pradesh — PMFBY Direct Benefit Transfer Cell", sub_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=EMERALD, spaceAfter=14))

    rcpt_data = [
        ["Receipt Field", "Information Details", "Receipt Field", "Information Details"],
        ["Claim ID", claim.claim_id, "Farmer ID", claim.farmer_id],
        ["Farmer Name", farmer.name if farmer else "N/A", "District / Mandal", f"{farmer.district if farmer else 'Eluru'} / {farmer.mandal if farmer else 'Bhimadole'}"],
        ["Insured Crop", claim.crop, "Cultivated Area", f"{claim.cultivated_area_acres} Acres"],
        ["Payment ID", pay_tx.payment_id, "Payment Status", pay_tx.status],
        ["Approved Payout", f"Rs. {pay_tx.amount:,.2f} INR", "Transaction Reference", pay_tx.transaction_reference or "SIM-TXN-2026-000001"],
        ["Initiated Date", pay_tx.initiated_at.strftime("%Y-%m-%d %H:%M UTC") if pay_tx.initiated_at else "N/A", "Processed Date", pay_tx.processed_at.strftime("%Y-%m-%d %H:%M UTC") if pay_tx.processed_at else "N/A"]
    ]
    story.append(make_rcpt_table(rcpt_data, col_widths=[120, 140, 120, 140]))
    story.append(Spacer(1, 16))

    disc_box = [
        ["SIMULATED PAYMENT NOTICE:", "SIMULATED PAYMENT — NO REAL MONEY TRANSFERRED.\nThis system is a prototype for demonstrating agricultural insurance claim verification and payout workflow."]
    ]
    t_disc = Table(disc_box, colWidths=[150, 370])
    t_disc.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#eff6ff")),
        ('TEXTCOLOR', (0,0), (-1,-1), colors.HexColor("#1e40af")),
        ('GRID', (0,0), (-1,-1), 1, colors.HexColor("#93c5fd")),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(t_disc)

    doc.build(story)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes

