import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from app.database import Base

class PayoutCalculation(Base):
    __tablename__ = "payout_calculations"

    id = Column(Integer, primary_key=True, index=True)
    claim_id = Column(String(50), ForeignKey("claims.claim_id"), unique=True, nullable=False, index=True)
    policy_id = Column(Integer, ForeignKey("insurance_policies.id"), nullable=False)
    
    insured_area_acres = Column(Float, nullable=False)
    verified_affected_area_acres = Column(Float, nullable=False)
    verified_damage_percent = Column(Float, nullable=False)
    sum_insured_per_acre = Column(Float, nullable=False)
    
    insured_amount = Column(Float, nullable=False)
    eligible_loss_amount = Column(Float, nullable=False)
    estimated_payout = Column(Float, nullable=False)
    currency = Column(String(10), nullable=False, default="INR")
    
    calculation_status = Column(String(50), nullable=False, default="CALCULATED", index=True)
    calculation_version = Column(Integer, nullable=False, default=1)
    calculation_inputs_json = Column(Text, nullable=True)

    calculated_at = Column(DateTime, default=datetime.datetime.utcnow)
    approved_at = Column(DateTime, nullable=True)
    approved_by = Column(String(50), nullable=True)

    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)
