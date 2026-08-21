import json
from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.insurance_policy import InsurancePolicy
from app.schemas.payout import PolicyCreate

def create_policy(db: Session, policy_in: PolicyCreate) -> InsurancePolicy:
    policy = InsurancePolicy(
        policy_code=policy_in.policyCode,
        state=policy_in.state,
        district=policy_in.district,
        crop=policy_in.crop,
        season=policy_in.season,
        sum_insured_per_acre=policy_in.sumInsuredPerAcre,
        maximum_eligible_damage_percent=policy_in.maximumEligibleDamagePercent,
        minimum_damage_percent=policy_in.minimumDamagePercent,
        effective_from=policy_in.effectiveFrom,
        effective_to=policy_in.effectiveTo,
        rules_json=policy_in.rulesJson,
        is_active=policy_in.isActive,
    )
    db.add(policy)
    db.commit()
    db.refresh(policy)
    return policy

def get_policy_by_id(db: Session, policy_id: int) -> Optional[InsurancePolicy]:
    return db.query(InsurancePolicy).filter(InsurancePolicy.id == policy_id).first()

def get_policy_by_code(db: Session, policy_code: str) -> Optional[InsurancePolicy]:
    return db.query(InsurancePolicy).filter(InsurancePolicy.policy_code == policy_code).first()

def list_policies(db: Session, active_only: bool = True) -> List[InsurancePolicy]:
    query = db.query(InsurancePolicy)
    if active_only:
        query = query.filter(InsurancePolicy.is_active == True)
    return query.order_by(InsurancePolicy.id.desc()).all()

def find_applicable_policy(db: Session, crop: str, district: str = "Eluru", state: str = "Andhra Pradesh") -> Optional[InsurancePolicy]:
    """
    Find best matching active insurance policy for given crop, district, and state.
    Falls back to any active policy for the crop or default active policy.
    """
    policy = db.query(InsurancePolicy).filter(
        InsurancePolicy.is_active == True,
        InsurancePolicy.crop.ilike(crop),
        InsurancePolicy.district.ilike(district)
    ).first()

    if not policy:
        policy = db.query(InsurancePolicy).filter(
            InsurancePolicy.is_active == True,
            InsurancePolicy.crop.ilike(crop)
        ).first()

    if not policy:
        policy = db.query(InsurancePolicy).filter(InsurancePolicy.is_active == True).first()

    return policy
