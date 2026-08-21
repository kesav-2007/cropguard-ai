import json
import datetime
from decimal import Decimal, ROUND_HALF_UP
from typing import List, Optional, Dict, Any
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.claim import Claim
from app.models.farmer import Farmer
from app.models.insurance_policy import InsurancePolicy
from app.models.officer_verification import OfficerVerification
from app.models.payout_calculation import PayoutCalculation
from app.models.claim_audit_event import ClaimAuditEvent
from app.services.policy_service import find_applicable_policy
from app.schemas.payout import (
    OfficerVerificationCreate,
    OfficerVerificationResponse,
    PayoutCalculationResponse,
    PolicyResponse
)

def record_audit_event(
    db: Session,
    claim_id: str,
    action: str,
    actor_id: str = "OFFICER-AP-001",
    actor_role: str = "AGRICULTURAL_OFFICER",
    previous_status: Optional[str] = None,
    new_status: Optional[str] = None,
    calculation_version: Optional[int] = None,
    details: Optional[Dict[str, Any]] = None
) -> ClaimAuditEvent:
    event = ClaimAuditEvent(
        claim_id=claim_id,
        actor_id=actor_id,
        actor_role=actor_role,
        action=action,
        previous_status=previous_status,
        new_status=new_status,
        calculation_version=calculation_version,
        details_json=json.dumps(details) if details else None
    )
    db.add(event)
    db.commit()
    db.refresh(event)
    return event

def get_claim_audit_events(db: Session, claim_id: str) -> List[ClaimAuditEvent]:
    return db.query(ClaimAuditEvent).filter(
        ClaimAuditEvent.claim_id == claim_id
    ).order_by(ClaimAuditEvent.created_at.asc()).all()

def save_officer_verification(
    db: Session,
    claim_id: str,
    verification_in: OfficerVerificationCreate,
    officer_id: str = "OFFICER-AP-001"
) -> OfficerVerification:
    claim = db.query(Claim).filter(Claim.claim_id == claim_id).first()
    if not claim:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Claim '{claim_id}' not found.")

    if verification_in.verifiedAffectedAreaAcres < 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Verified affected area cannot be negative.")

    if claim.cultivated_area_acres <= 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Insured area must be greater than zero.")

    if verification_in.verifiedAffectedAreaAcres > claim.cultivated_area_acres:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Verified affected area ({verification_in.verifiedAffectedAreaAcres} acres) cannot exceed insured area ({claim.cultivated_area_acres} acres)."
        )

    if verification_in.verifiedDamagePercent < 0 or verification_in.verifiedDamagePercent > 100:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Verified damage percentage must be between 0 and 100.")

    existing_ver = db.query(OfficerVerification).filter(OfficerVerification.claim_id == claim_id).first()
    prev_status = claim.status

    if existing_ver:
        existing_ver.verified_area_acres = verification_in.verifiedAffectedAreaAcres
        existing_ver.verified_damage_percent = verification_in.verifiedDamagePercent
        existing_ver.verification_method = verification_in.verificationMethod
        existing_ver.remarks = verification_in.remarks
        existing_ver.officer_id = officer_id
        existing_ver.verified_at = datetime.datetime.utcnow()
        ver = existing_ver
    else:
        ver = OfficerVerification(
            claim_id=claim_id,
            officer_id=officer_id,
            verified_area_acres=verification_in.verifiedAffectedAreaAcres,
            verified_damage_percent=verification_in.verifiedDamagePercent,
            verification_method=verification_in.verificationMethod,
            remarks=verification_in.remarks
        )
        db.add(ver)

    claim.status = "FIELD_VERIFICATION"
    db.commit()
    db.refresh(ver)
    db.refresh(claim)

    record_audit_event(
        db,
        claim_id=claim_id,
        actor_id=officer_id,
        action="OFFICER_VERIFICATION_RECORDED",
        previous_status=prev_status,
        new_status="FIELD_VERIFICATION",
        details={
            "verified_area_acres": verification_in.verifiedAffectedAreaAcres,
            "verified_damage_percent": verification_in.verifiedDamagePercent,
            "verification_method": verification_in.verificationMethod,
            "remarks": verification_in.remarks
        }
    )

    return ver

def get_officer_verification(db: Session, claim_id: str) -> Optional[OfficerVerification]:
    return db.query(OfficerVerification).filter(OfficerVerification.claim_id == claim_id).first()

def calculate_payout(
    db: Session,
    claim_id: str,
    policy_id: Optional[int] = None
) -> PayoutCalculation:
    claim = db.query(Claim).filter(Claim.claim_id == claim_id).first()
    if not claim:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Claim '{claim_id}' not found.")

    farmer = db.query(Farmer).filter(Farmer.farmer_id == claim.farmer_id).first()
    district = farmer.district if farmer else "Eluru"
    state = getattr(farmer, "state", "Andhra Pradesh")

    if policy_id:
        policy = db.query(InsurancePolicy).filter(InsurancePolicy.id == policy_id).first()
    else:
        policy = find_applicable_policy(db, crop=claim.crop, district=district, state=state)

    if not policy or not policy.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No active insurance policy found for this claim.")

    ver = db.query(OfficerVerification).filter(OfficerVerification.claim_id == claim_id).first()
    if not ver:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Officer verification is required before calculating payout. Run officer verification first."
        )

    # Perform strict validations
    insured_area = claim.cultivated_area_acres
    verified_affected_area = ver.verified_area_acres
    verified_damage_pct = ver.verified_damage_percent

    if insured_area <= 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Insured area must be greater than zero.")
    if verified_affected_area < 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Verified affected area cannot be negative.")
    if verified_affected_area > insured_area:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Verified affected area ({verified_affected_area}) cannot exceed insured area ({insured_area})."
        )
    if verified_damage_pct < 0 or verified_damage_pct > 100:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Verified damage percentage must be between 0 and 100.")

    # High-precision Decimal arithmetic for monetary fields
    dec_insured_area = Decimal(str(insured_area))
    dec_sum_insured_rate = Decimal(str(policy.sum_insured_per_acre))
    dec_damage_pct = Decimal(str(verified_damage_pct))
    dec_max_damage_pct = Decimal(str(policy.maximum_eligible_damage_percent))
    dec_min_damage_pct = Decimal(str(policy.minimum_damage_percent))

    # Formulas
    dec_insured_amount = (dec_insured_area * dec_sum_insured_rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    
    # Cap effective damage percentage at policy maximum
    effective_damage_pct = min(dec_damage_pct, dec_max_damage_pct)
    
    # If damage is below policy minimum threshold, zero payout
    if dec_damage_pct < dec_min_damage_pct:
        dec_eligible_loss = Decimal("0.00")
    else:
        dec_eligible_loss = (dec_insured_amount * (effective_damage_pct / Decimal("100.0"))).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    dec_estimated_payout = dec_eligible_loss

    existing_calc = db.query(PayoutCalculation).filter(PayoutCalculation.claim_id == claim_id).first()
    version = (existing_calc.calculation_version + 1) if existing_calc else 1
    prev_status = claim.status

    inputs_json = json.dumps({
        "claim_id": claim_id,
        "policy_id": policy.id,
        "policy_code": policy.policy_code,
        "insured_area_acres": insured_area,
        "verified_affected_area_acres": verified_affected_area,
        "verified_damage_percent": verified_damage_pct,
        "sum_insured_per_acre": policy.sum_insured_per_acre,
        "maximum_eligible_damage_percent": policy.maximum_eligible_damage_percent,
        "minimum_damage_percent": policy.minimum_damage_percent,
        "calculation_timestamp": datetime.datetime.utcnow().isoformat()
    })

    if existing_calc:
        existing_calc.policy_id = policy.id
        existing_calc.insured_area_acres = float(dec_insured_area)
        existing_calc.verified_affected_area_acres = float(verified_affected_area)
        existing_calc.verified_damage_percent = float(verified_damage_pct)
        existing_calc.sum_insured_per_acre = float(dec_sum_insured_rate)
        existing_calc.insured_amount = float(dec_insured_amount)
        existing_calc.eligible_loss_amount = float(dec_eligible_loss)
        existing_calc.estimated_payout = float(dec_estimated_payout)
        existing_calc.calculation_status = "PENDING_OFFICER_APPROVAL"
        existing_calc.calculation_version = version
        existing_calc.calculation_inputs_json = inputs_json
        existing_calc.calculated_at = datetime.datetime.utcnow()
        existing_calc.approved_at = None
        existing_calc.approved_by = None
        calc = existing_calc
    else:
        calc = PayoutCalculation(
            claim_id=claim_id,
            policy_id=policy.id,
            insured_area_acres=float(dec_insured_area),
            verified_affected_area_acres=float(verified_affected_area),
            verified_damage_percent=float(verified_damage_pct),
            sum_insured_per_acre=float(dec_sum_insured_rate),
            insured_amount=float(dec_insured_amount),
            eligible_loss_amount=float(dec_eligible_loss),
            estimated_payout=float(dec_estimated_payout),
            currency="INR",
            calculation_status="PENDING_OFFICER_APPROVAL",
            calculation_version=version,
            calculation_inputs_json=inputs_json
        )
        db.add(calc)

    claim.status = "OFFICER_REVIEW"
    db.commit()
    db.refresh(calc)
    db.refresh(claim)

    record_audit_event(
        db,
        claim_id=claim_id,
        actor_id="SYSTEM_CALCULATION_ENGINE",
        actor_role="SYSTEM",
        action="PAYOUT_CALCULATED",
        previous_status=prev_status,
        new_status="PENDING_OFFICER_APPROVAL",
        calculation_version=version,
        details={
            "policy_code": policy.policy_code,
            "insured_amount": float(dec_insured_amount),
            "estimated_eligible_loss": float(dec_eligible_loss),
            "estimated_payout": float(dec_estimated_payout),
        }
    )

    return calc

def get_payout_calculation(db: Session, claim_id: str) -> Optional[PayoutCalculation]:
    return db.query(PayoutCalculation).filter(PayoutCalculation.claim_id == claim_id).first()

def approve_payout(
    db: Session,
    claim_id: str,
    officer_id: str = "OFFICER-AP-001",
    remarks: Optional[str] = None
) -> PayoutCalculation:
    calc = db.query(PayoutCalculation).filter(PayoutCalculation.claim_id == claim_id).first()
    if not calc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"No payout calculation exists for claim '{claim_id}'. Run payout calculation first."
        )

    ver = db.query(OfficerVerification).filter(OfficerVerification.claim_id == claim_id).first()
    if not ver:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Officer verification is required before approving payout."
        )

    claim = db.query(Claim).filter(Claim.claim_id == claim_id).first()
    if not claim:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Claim '{claim_id}' not found.")

    prev_status = calc.calculation_status
    prev_claim_status = claim.status

    calc.calculation_status = "OFFICER_APPROVED"
    calc.approved_at = datetime.datetime.utcnow()
    calc.approved_by = officer_id

    claim.status = "APPROVED"

    db.commit()
    db.refresh(calc)
    db.refresh(claim)

    record_audit_event(
        db,
        claim_id=claim_id,
        actor_id=officer_id,
        actor_role="AGRICULTURAL_OFFICER",
        action="PAYOUT_OFFICER_APPROVED",
        previous_status=prev_status,
        new_status="OFFICER_APPROVED",
        calculation_version=calc.calculation_version,
        details={
            "approved_by": officer_id,
            "estimated_payout": calc.estimated_payout,
            "remarks": remarks
        }
    )

    return calc
