"""
Seed data generator for Crop Insurance Claim Verification System (Phases 1, 2, 3, 3.5 & 4).
Populates sample farmers, claims, field boundaries, satellite imagery, Gemini AI assessments, and Phase 4 UAV drone evidence.
"""
from app.database import SessionLocal, engine, Base
from app.models.farmer import Farmer
from app.models.claim import Claim
from app.models.sms_message import SMSMessage
from app.models.field_boundary import FieldBoundary
from app.models.satellite_image import SatelliteImage
from app.models.satellite_analysis import SatelliteAnalysis
from app.models.ai_assessment import AIAssessment
from app.models.drone_verification import DroneVerification
from app.models.drone_image import DroneImage
from app.models.drone_analysis import DroneAnalysis
from app.models.insurance_policy import InsurancePolicy
from app.models.officer_verification import OfficerVerification
from app.models.payout_calculation import PayoutCalculation
from app.models.claim_audit_event import ClaimAuditEvent
from app.models.user import User
from app.services.auth_service import hash_password

def seed_database():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    # Always ensure Demo User Accounts exist
    if not db.query(User).filter(User.farmer_id == "FAR-2026-000001").first():
        db.add(User(
            user_id="USR-2026-FAR001",
            name="Ravi Kumar",
            phone="9876543210",
            email="ravi.kumar@farmer.ap.gov.in",
            password_hash=hash_password("farmer123"),
            role="FARMER",
            farmer_id="FAR-2026-000001",
            is_active=True
        ))

    if not db.query(User).filter(User.user_id == "OFFICER-AP-001").first():
        db.add(User(
            user_id="OFFICER-AP-001",
            name="District Insurance Officer",
            phone="9999900001",
            email="officer@cropguard.gov.in",
            password_hash=hash_password("officer123"),
            role="OFFICER",
            is_active=True
        ))
    db.commit()

    if db.query(Claim).filter(Claim.claim_id == "CLM-2026-000003").first() and db.query(AIAssessment).filter(AIAssessment.claim_id == "CLM-2026-000003").first():
        print("Database already contains complete seed data for CLM-2026-000003. Skipping remaining seed generation.")
        db.close()
        return

    print("Seeding database with sample farmers, claims, field boundaries, satellite scenes, Gemini AI assessments, Drone evidence & Phase 5A Policies/Payouts...")

    sample_farmers = [
        {
            "farmer_id": "FAR-2026-000001",
            "name": "Ravi Kumar",
            "phone": "9876543210",
            "district": "Eluru",
            "mandal": "Bhimadole",
            "village": "Pulla"
        },
        {
            "farmer_id": "FAR-2026-000002",
            "name": "Venkateswara Rao",
            "phone": "9123456789",
            "district": "West Godavari",
            "mandal": "Tadepalligudem",
            "village": "Kadapaka"
        },
        {
            "farmer_id": "FAR-2026-000003",
            "name": "Lakshmi Devi",
            "phone": "9848022334",
            "district": "Guntur",
            "mandal": "Tenali",
            "village": "Angalakuduru"
        }
    ]

    for f in sample_farmers:
        if not db.query(Farmer).filter_by(farmer_id=f["farmer_id"]).first():
            db.add(Farmer(**f))
    db.commit()

    # Seed Demo User Accounts
    if not db.query(User).filter(User.farmer_id == "FAR-2026-000001").first():
        db.add(User(
            user_id="USR-2026-FAR001",
            name="Ravi Kumar",
            phone="9876543210",
            email="ravi.kumar@farmer.ap.gov.in",
            password_hash=hash_password("farmer123"),
            role="FARMER",
            farmer_id="FAR-2026-000001",
            is_active=True
        ))

    if not db.query(User).filter(User.user_id == "OFFICER-AP-001").first():
        db.add(User(
            user_id="OFFICER-AP-001",
            name="District Insurance Officer",
            phone="9999900001",
            email="officer@cropguard.gov.in",
            password_hash=hash_password("officer123"),
            role="OFFICER",
            officer_id="OFFICER-AP-001",
            is_active=True
        ))
    db.commit()

    sample_claims = [
        {
            "claim_id": "CLM-2026-000001",
            "farmer_id": "FAR-2026-000001",
            "survey_number": "124/3B",
            "crop": "Paddy",
            "cultivated_area_acres": 4.52,
            "damage_type": "Flood",
            "damage_date": "2026-08-05",
            "status": "COMBINED_EVIDENCE",
            "latitude": 16.8045,
            "longitude": 81.2585
        },
        {
            "claim_id": "CLM-2026-000002",
            "farmer_id": "FAR-2026-000002",
            "survey_number": "89/1A",
            "crop": "Cotton",
            "cultivated_area_acres": 6.2,
            "damage_type": "Pest",
            "damage_date": "2026-08-08",
            "status": "UNDER_REVIEW",
            "latitude": 16.8321,
            "longitude": 81.5274
        },
        {
            "claim_id": "CLM-2026-000003",
            "farmer_id": "FAR-2026-000001",
            "survey_number": "45/2A",
            "crop": "Paddy",
            "cultivated_area_acres": 4.1,
            "damage_type": "Flood",
            "damage_date": "2026-08-05",
            "status": "COMBINED_EVIDENCE",
            "latitude": 16.7107,
            "longitude": 81.0952
        }
    ]

    for c in sample_claims:
        if not db.query(Claim).filter_by(claim_id=c["claim_id"]).first():
            db.add(Claim(**c))
    db.commit()

    # Seed Field Boundary for CLM-2026-000001
    boundary_geo = {
        "type": "Polygon",
        "coordinates": [
            [
                [81.2580, 16.8040],
                [81.2590, 16.8040],
                [81.2590, 16.8050],
                [81.2580, 16.8050],
                [81.2580, 16.8040]
            ]
        ]
    }
    field_bound = FieldBoundary(
        claim_id="CLM-2026-000001",
        geometry=boundary_geo,
        area_acres=4.52
    )
    db.add(field_bound)

    field_bound3 = FieldBoundary(
        claim_id="CLM-2026-000003",
        geometry={
            "type": "Polygon",
            "coordinates": [
                [
                    [81.0945, 16.7102],
                    [81.0959, 16.7102],
                    [81.0959, 16.7112],
                    [81.0945, 16.7112],
                    [81.0945, 16.7102]
                ]
            ]
        },
        area_acres=4.1
    )
    db.add(field_bound3)

    # Seed Satellite Imagery
    sat_before = SatelliteImage(
        claim_id="CLM-2026-000001",
        satellite="SENTINEL_2",
        acquisition_date="2026-07-28",
        cloud_percentage=4.2,
        image_type="BEFORE",
        image_reference="CDSE-SENTINEL_2-S2B_MSIL2A_20260728T050649_N0500_R019_T44QKE",
        thumbnail_url="https://catalogue.dataspace.copernicus.eu/odata/v1/Products(S2B_MSIL2A_20260728T050649_N0500_R019_T44QKE)/$value",
        bbox=[81.2580, 16.8040, 81.2590, 16.8050],
        data_source="COPERNICUS_CDSE",
        product_id="S2B_MSIL2A_20260728T050649_N0500_R019_T44QKE",
        is_demo=False
    )
    sat_after = SatelliteImage(
        claim_id="CLM-2026-000001",
        satellite="SENTINEL_2",
        acquisition_date="2026-08-12",
        cloud_percentage=8.5,
        image_type="AFTER",
        image_reference="CDSE-SENTINEL_2-S2A_MSIL2A_20260812T050649_N0500_R019_T44QKE",
        thumbnail_url="https://catalogue.dataspace.copernicus.eu/odata/v1/Products(S2A_MSIL2A_20260812T050649_N0500_R019_T44QKE)/$value",
        bbox=[81.2580, 16.8040, 81.2590, 16.8050],
        data_source="COPERNICUS_CDSE",
        product_id="S2A_MSIL2A_20260812T050649_N0500_R019_T44QKE",
        is_demo=False
    )
    db.add(sat_before)
    db.add(sat_after)

    # Seed Satellite Analysis (NDVI & Flood)
    ndvi_analysis = SatelliteAnalysis(
        claim_id="CLM-2026-000001",
        analysis_type="NDVI",
        satellite="SENTINEL_2",
        before_date="2026-07-28",
        after_date="2026-08-12",
        field_area_acres=4.52,
        mean_before=0.72,
        mean_after=0.31,
        change_value=-0.41,
        change_percent=-56.94,
        data_source="COPERNICUS_CDSE",
        is_demo=False,
        provenance_json={
            "source": "COPERNICUS_CDSE",
            "processingLevel": "Level-2A Bottom-Of-Atmosphere (BOA) Surface Reflectance",
            "bandsUsed": {"NIR": "B08 (842 nm)", "RED": "B04 (665 nm)"},
            "resolutionMeters": 10,
            "crs": "EPSG:4326 (WGS84)",
            "reflectanceScalingFactor": 10000.0
        }
    )
    flood_analysis = SatelliteAnalysis(
        claim_id="CLM-2026-000001",
        analysis_type="FLOOD",
        satellite="SENTINEL_1",
        before_date="2026-07-28",
        after_date="2026-08-12",
        field_area_acres=4.52,
        mean_before=0.0,
        mean_after=0.0,
        change_value=2.71,
        change_percent=59.90,
        data_source="COPERNICUS_CDSE",
        is_demo=False,
        thresholds_json={"changeThresholdDb": -3.0, "absoluteThresholdDb": -15.0},
        provenance_json={
            "source": "COPERNICUS_CDSE",
            "processingLevel": "Sentinel-1 IW GRD Ground Range Detected",
            "polarization": "VV",
            "resolutionMeters": 20,
            "crs": "EPSG:4326 (WGS84)",
            "methodology": "Prototype satellite water-change indicator"
        }
    )
    db.add(ndvi_analysis)
    db.add(flood_analysis)

    # Seed Phase 4 Drone Verification, Image & Analysis
    drone_ver = DroneVerification(
        claim_id="CLM-2026-000001",
        status="COMPLETED",
        priority="HIGH",
        reason="Verify localized paddy inundation and ground-truth satellite radar observations"
    )
    db.add(drone_ver)
    db.flush()

    drone_img = DroneImage(
        claim_id="CLM-2026-000001",
        verification_id=drone_ver.id,
        filename="pulla_paddy_field_ortho.tif",
        file_type="GeoTIFF",
        file_size=42500000,
        capture_date="2026-08-14",
        latitude=16.8045,
        longitude=81.2585,
        altitude=120.0,
        resolution_cm=5.0,
        image_width=4000,
        image_height=3000,
        is_orthomosaic=True,
        is_georeferenced=True,
        crs="EPSG:4326",
        file_path="uploads/drone/CLM-2026-000001_ortho.tif",
        processing_status="PROCESSED",
        is_demo=False,
        metadata_json={"field_overlap_verified": True}
    )
    db.add(drone_img)
    db.flush()

    drone_an = DroneAnalysis(
        claim_id="CLM-2026-000001",
        image_id=drone_img.id,
        analysis_type="RGB_VEGETATION_INDICATOR",
        field_area_acres=4.52,
        vegetation_area_acres=2.18,
        potentially_affected_area_acres=2.34,
        water_indicator_area_acres=1.90,
        vegetation_percentage=48.2,
        affected_percentage=51.8,
        water_percentage=42.0,
        analysis_method="RGB vegetation indicator (Visible Green Index VGI)",
        thresholds_json={"vgiThreshold": 0.05, "luminanceThreshold": 100},
        provenance_json={
            "source": "DRONE_UPLOAD",
            "filename": "pulla_paddy_field_ortho.tif",
            "captureDate": "2026-08-14",
            "resolutionCm": 5.0,
            "crs": "EPSG:4326",
            "processingMethod": "RGB vegetation indicator (Visible Green Index VGI)"
        },
        is_demo=False,
        processing_status="COMPLETED"
    )
    db.add(drone_an)

    # Seed AI Assessment
    ai_assessment = AIAssessment(
        claim_id="CLM-2026-000001",
        severity="HIGH",
        evidence_summary=[
            "Sentinel-2 spectral analysis detected a significant NDVI drop of -56.94%.",
            "Sentinel-1 SAR radar detected 59.9% satellite-detected water-affected area on field polygon.",
            "High-resolution UAV drone imagery (5cm) confirmed 51.8% potentially affected visible area and 42.0% visual water indicator.",
            "Satellite and drone observations show HIGH consistency across independent observation dates."
        ],
        consistency="HIGH",
        recommended_action="FIELD_VERIFICATION",
        limitations=[
            "Satellite resolution is 10m (Sentinel-2) / 20m (Sentinel-1 SAR). Drone resolution is 5cm.",
            "RGB drone imagery calculates visible vegetation indicators (VGI / ExG), not true NDVI."
        ],
        confidence=0.92,
        model="gemini-1.5-flash",
        is_demo=False
    )
    db.add(ai_assessment)

    # Seed SMS log
    sms = SMSMessage(
        phone="9876543210",
        message="Dear Farmer, your claim CLM-2026-000001 has been analyzed using combined Sentinel satellite data and high-resolution UAV drone evidence. Status: COMBINED_EVIDENCE.",
        status="SIMULATED"
    )
    db.add(sms)

    # Seed Phase 5A Insurance Policies (DEMO Configurable Policies)
    policy_paddy = InsurancePolicy(
        policy_code="AP-PMFBY-2026-PADDY",
        state="Andhra Pradesh",
        district="Eluru",
        crop="Paddy",
        season="Kharif 2026",
        sum_insured_per_acre=25000.0,
        maximum_eligible_damage_percent=100.0,
        minimum_damage_percent=10.0,
        effective_from="2026-06-01",
        effective_to="2026-11-30",
        rules_json='{"demoNote": "Standard PMFBY Kharif 2026 Paddy Coverage Notification (DEMO Rules)"}',
        is_active=True
    )
    policy_cotton = InsurancePolicy(
        policy_code="AP-PMFBY-2026-COTTON",
        state="Andhra Pradesh",
        district="Guntur",
        crop="Cotton",
        season="Kharif 2026",
        sum_insured_per_acre=32000.0,
        maximum_eligible_damage_percent=100.0,
        minimum_damage_percent=15.0,
        effective_from="2026-06-01",
        effective_to="2026-11-30",
        rules_json='{"demoNote": "Standard PMFBY Kharif 2026 Cotton Coverage Notification (DEMO Rules)"}',
        is_active=True
    )
    db.add(policy_paddy)
    db.add(policy_cotton)
    db.flush()

    # Seed Officer Verification for CLM-2026-000001
    officer_ver = OfficerVerification(
        claim_id="CLM-2026-000001",
        officer_id="OFFICER-AP-001",
        verified_area_acres=3.2,
        verified_damage_percent=65.0,
        verification_method="SATELLITE_DRONE_FIELD",
        remarks="Field boundary verified via Sentinel-1 SAR flood imagery, 5cm orthomosaic UAV drone, and officer ground inspection."
    )
    db.add(officer_ver)

    # Seed Payout Calculation for CLM-2026-000001
    # 4.5 acres * 25000 = 112,500 insured amount. 65% damage = 73,125 eligible payout
    payout_calc = PayoutCalculation(
        claim_id="CLM-2026-000001",
        policy_id=policy_paddy.id,
        insured_area_acres=4.5,
        verified_affected_area_acres=3.2,
        verified_damage_percent=65.0,
        sum_insured_per_acre=25000.0,
        insured_amount=112500.0,
        eligible_loss_amount=73125.0,
        estimated_payout=73125.0,
        currency="INR",
        calculation_status="PENDING_OFFICER_APPROVAL",
        calculation_version=1,
        calculation_inputs_json='{"claim_id": "CLM-2026-000001", "policy_code": "AP-PMFBY-2026-PADDY", "insured_area": 4.5, "verified_area": 3.2, "damage_pct": 65.0, "rate": 25000.0}'
    )
    db.add(payout_calc)

    # Seed Audit Log
    audit_ev = ClaimAuditEvent(
        claim_id="CLM-2026-000001",
        actor_id="OFFICER-AP-001",
        actor_role="AGRICULTURAL_OFFICER",
        action="PAYOUT_CALCULATED",
        previous_status="FIELD_VERIFICATION",
        new_status="PENDING_OFFICER_APPROVAL",
        calculation_version=1,
        details_json='{"insured_amount": 112500.0, "estimated_payout": 73125.0}'
    )
    db.add(audit_ev)

    # Seed satellite imagery for CLM-2026-000003 if missing
    if not db.query(SatelliteImage).filter(SatelliteImage.claim_id == "CLM-2026-000003").first():
        db.add(SatelliteImage(
            claim_id="CLM-2026-000003",
            satellite="SENTINEL_2",
            acquisition_date="2026-07-28",
            cloud_percentage=3.5,
            image_type="BEFORE",
            image_reference="CDSE-SENTINEL_2-S2B_MSIL2A_20260728T050649_N0500_R019_T44QKE",
            thumbnail_url="https://catalogue.dataspace.copernicus.eu/odata/v1/Products(S2B_MSIL2A_20260728T050649_N0500_R019_T44QKE)/$value",
            bbox=[81.0945, 16.7102, 81.0959, 16.7112],
            data_source="COPERNICUS_CDSE",
            product_id="S2B_MSIL2A_20260728T050649_N0500_R019_T44QKE",
            is_demo=False
        ))
        db.add(SatelliteImage(
            claim_id="CLM-2026-000003",
            satellite="SENTINEL_2",
            acquisition_date="2026-08-12",
            cloud_percentage=7.8,
            image_type="AFTER",
            image_reference="CDSE-SENTINEL_2-S2A_MSIL2A_20260812T050649_N0500_R019_T44QKE",
            thumbnail_url="https://catalogue.dataspace.copernicus.eu/odata/v1/Products(S2A_MSIL2A_20260812T050649_N0500_R019_T44QKE)/$value",
            bbox=[81.0945, 16.7102, 81.0959, 16.7112],
            data_source="COPERNICUS_CDSE",
            product_id="S2A_MSIL2A_20260812T050649_N0500_R019_T44QKE",
            is_demo=False
        ))

    # Seed Satellite Analysis for CLM-2026-000003 if missing
    if not db.query(SatelliteAnalysis).filter(SatelliteAnalysis.claim_id == "CLM-2026-000003").first():
        db.add(SatelliteAnalysis(
            claim_id="CLM-2026-000003",
            analysis_type="NDVI",
            satellite="SENTINEL_2",
            before_date="2026-07-28",
            after_date="2026-08-12",
            field_area_acres=4.1,
            mean_before=0.6842,
            mean_after=0.1743,
            change_value=-0.5099,
            change_percent=-74.52,
            data_source="COPERNICUS_CDSE",
            is_demo=False,
            provenance_json={
                "source": "COPERNICUS_CDSE",
                "processingLevel": "Level-2A Bottom-Of-Atmosphere (BOA) Surface Reflectance",
                "bandsUsed": {"NIR": "B08 (842 nm)", "RED": "B04 (665 nm)"},
                "resolutionMeters": 10,
                "crs": "EPSG:4326 (WGS84)",
                "reflectanceScalingFactor": 10000.0
            }
        ))
        db.add(SatelliteAnalysis(
            claim_id="CLM-2026-000003",
            analysis_type="FLOOD",
            satellite="SENTINEL_1",
            before_date="2026-07-28",
            after_date="2026-08-12",
            field_area_acres=4.1,
            mean_before=0.0,
            mean_after=0.0,
            change_value=2.48,
            change_percent=60.4,
            data_source="COPERNICUS_CDSE",
            is_demo=False,
            thresholds_json={"changeThresholdDb": -3.0, "absoluteThresholdDb": -15.0},
            provenance_json={
                "source": "COPERNICUS_CDSE",
                "processingLevel": "Sentinel-1 IW GRD Ground Range Detected",
                "polarization": "VV",
                "resolutionMeters": 20,
                "crs": "EPSG:4326 (WGS84)",
                "methodology": "Prototype satellite water-change indicator"
            }
        ))

    # Seed AI Assessment for CLM-2026-000003 if missing
    if not db.query(AIAssessment).filter(AIAssessment.claim_id == "CLM-2026-000003").first():
        db.add(AIAssessment(
            claim_id="CLM-2026-000003",
            severity="HIGH",
            evidence_summary=[
                "Sentinel-2 optical analysis detected a steep NDVI drop from 0.6842 to 0.1743 (-74.52%).",
                "Sentinel-1 SAR radar analysis indicates 60.4% water-affected field area (2.48 acres).",
                "Area consistency is verified between claimed area (4.1 acres) and boundary polygon."
            ],
            consistency="HIGH",
            recommended_action="OFFICER_REVIEW",
            limitations=[
                "Sentinel-2 optical sensors require clear skies (cloud cover < 30%).",
                "Sentinel-1 SAR inundation algorithm assumes low radar backscatter over standing water."
            ],
            confidence=0.92,
            model="gemini-3.5-flash",
            is_demo=False
        ))

    # Seed Officer Verification for CLM-2026-000003 if missing
    if not db.query(OfficerVerification).filter(OfficerVerification.claim_id == "CLM-2026-000003").first():
        db.add(OfficerVerification(
            claim_id="CLM-2026-000003",
            officer_id="OFFICER-AP-001",
            verified_area_acres=3.0,
            verified_damage_percent=60.0,
            verification_method="SATELLITE_DRONE_FIELD",
            remarks="Field boundary verified via Sentinel-1 SAR flood imagery, Sentinel-2 spectral indices, and officer ground inspection."
        ))

    # Seed Payout Calculation for CLM-2026-000003 if missing
    if not db.query(PayoutCalculation).filter(PayoutCalculation.claim_id == "CLM-2026-000003").first():
        db.add(PayoutCalculation(
            claim_id="CLM-2026-000003",
            policy_id=policy_paddy.id,
            insured_area_acres=4.1,
            verified_affected_area_acres=3.0,
            verified_damage_percent=60.0,
            sum_insured_per_acre=25000.0,
            insured_amount=102500.0,
            eligible_loss_amount=61500.0,
            estimated_payout=61500.0,
            currency="INR",
            calculation_status="PENDING_OFFICER_APPROVAL",
            calculation_version=1,
            calculation_inputs_json='{"claim_id": "CLM-2026-000003", "policy_code": "AP-PMFBY-2026-PADDY", "insured_area": 4.1, "verified_area": 3.0, "damage_pct": 60.0, "rate": 25000.0}'
        ))

    db.commit()
    db.close()
    print("Database seeding (Phases 1-5A) completed successfully!")

if __name__ == "__main__":
    seed_database()
