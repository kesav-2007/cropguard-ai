import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, ConfigDict

# --- Insurance Policy Schemas ---
class PolicyCreate(BaseModel):
    policyCode: str = Field(..., description="Unique policy code (e.g. AP-PMFBY-2026-PADDY)")
    state: str = Field("Andhra Pradesh")
    district: str = Field("Eluru")
    crop: str = Field("Paddy")
    season: str = Field("Kharif 2026")
    sumInsuredPerAcre: float = Field(..., gt=0)
    maximumEligibleDamagePercent: float = Field(100.0, ge=0, le=100)
    minimumDamagePercent: float = Field(10.0, ge=0, le=100)
    effectiveFrom: str = Field("2026-06-01")
    effectiveTo: str = Field("2026-11-30")
    rulesJson: Optional[str] = None
    isActive: bool = True

class PolicyResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: int
    policyCode: str = Field(..., validation_alias="policy_code", serialization_alias="policyCode")
    state: str
    district: str
    crop: str
    season: str
    sumInsuredPerAcre: float = Field(..., validation_alias="sum_insured_per_acre", serialization_alias="sumInsuredPerAcre")
    maximumEligibleDamagePercent: float = Field(..., validation_alias="maximum_eligible_damage_percent", serialization_alias="maximumEligibleDamagePercent")
    minimumDamagePercent: float = Field(..., validation_alias="minimum_damage_percent", serialization_alias="minimumDamagePercent")
    effectiveFrom: str = Field(..., validation_alias="effective_from", serialization_alias="effectiveFrom")
    effectiveTo: str = Field(..., validation_alias="effective_to", serialization_alias="effectiveTo")
    rulesJson: Optional[str] = Field(None, validation_alias="rules_json", serialization_alias="rulesJson")
    isActive: bool = Field(..., validation_alias="is_active", serialization_alias="isActive")
    createdAt: datetime.datetime = Field(..., validation_alias="created_at", serialization_alias="createdAt")
    updatedAt: datetime.datetime = Field(..., validation_alias="updated_at", serialization_alias="updatedAt")


# --- Officer Verification Schemas ---
class OfficerVerificationCreate(BaseModel):
    verifiedAffectedAreaAcres: float = Field(..., ge=0)
    verifiedDamagePercent: float = Field(..., ge=0, le=100)
    verificationMethod: str = Field("SATELLITE_DRONE_FIELD")
    remarks: Optional[str] = None

class OfficerVerificationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: int
    claimId: str = Field(..., validation_alias="claim_id", serialization_alias="claimId")
    officerId: str = Field(..., validation_alias="officer_id", serialization_alias="officerId")
    verifiedAffectedAreaAcres: float = Field(..., validation_alias="verified_area_acres", serialization_alias="verifiedAffectedAreaAcres")
    verifiedDamagePercent: float = Field(..., validation_alias="verified_damage_percent", serialization_alias="verifiedDamagePercent")
    verificationMethod: str = Field(..., validation_alias="verification_method", serialization_alias="verificationMethod")
    remarks: Optional[str] = None
    verifiedAt: datetime.datetime = Field(..., validation_alias="verified_at", serialization_alias="verifiedAt")


# --- Payout Calculation Schemas ---
class PayoutCalculationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    claimId: str = Field(..., validation_alias="claim_id", serialization_alias="claimId")
    policyId: int = Field(..., validation_alias="policy_id", serialization_alias="policyId")
    policyCode: Optional[str] = Field(None, validation_alias="policy_code", serialization_alias="policyCode")
    crop: Optional[str] = None
    insuredAreaAcres: float = Field(..., validation_alias="insured_area_acres", serialization_alias="insuredAreaAcres")
    verifiedAffectedAreaAcres: float = Field(..., validation_alias="verified_affected_area_acres", serialization_alias="verifiedAffectedAreaAcres")
    verifiedDamagePercent: float = Field(..., validation_alias="verified_damage_percent", serialization_alias="verifiedDamagePercent")
    sumInsuredPerAcre: float = Field(..., validation_alias="sum_insured_per_acre", serialization_alias="sumInsuredPerAcre")
    insuredAmount: float = Field(..., validation_alias="insured_amount", serialization_alias="insuredAmount")
    estimatedEligibleLoss: float = Field(..., validation_alias="eligible_loss_amount", serialization_alias="estimatedEligibleLoss")
    estimatedPayout: float = Field(..., validation_alias="estimated_payout", serialization_alias="estimatedPayout")
    currency: str = Field("INR", validation_alias="currency", serialization_alias="currency")
    calculationStatus: str = Field(..., validation_alias="calculation_status", serialization_alias="calculationStatus")
    calculationVersion: int = Field(..., validation_alias="calculation_version", serialization_alias="calculationVersion")
    requiresOfficerApproval: bool = True
    calculatedAt: datetime.datetime = Field(..., validation_alias="calculated_at", serialization_alias="calculatedAt")
    approvedAt: Optional[datetime.datetime] = Field(None, validation_alias="approved_at", serialization_alias="approvedAt")
    approvedBy: Optional[str] = Field(None, validation_alias="approved_by", serialization_alias="approvedBy")


class PayoutApprovalRequest(BaseModel):
    officerId: str = Field("OFFICER-AP-001")
    approvalRemarks: Optional[str] = None


# --- Claim Audit Event Schemas ---
class ClaimAuditEventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: int
    claimId: str = Field(..., validation_alias="claim_id", serialization_alias="claimId")
    actorId: str = Field(..., validation_alias="actor_id", serialization_alias="actorId")
    actorRole: str = Field(..., validation_alias="actor_role", serialization_alias="actorRole")
    action: str
    previousStatus: Optional[str] = Field(None, validation_alias="previous_status", serialization_alias="previousStatus")
    newStatus: Optional[str] = Field(None, validation_alias="new_status", serialization_alias="newStatus")
    calculationVersion: Optional[int] = Field(None, validation_alias="calculation_version", serialization_alias="calculationVersion")
    detailsJson: Optional[str] = Field(None, validation_alias="details_json", serialization_alias="detailsJson")
    createdAt: datetime.datetime = Field(..., validation_alias="created_at", serialization_alias="createdAt")
