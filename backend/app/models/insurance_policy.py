import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text
from app.database import Base

class InsurancePolicy(Base):
    __tablename__ = "insurance_policies"

    id = Column(Integer, primary_key=True, index=True)
    policy_code = Column(String(50), unique=True, index=True, nullable=False)
    state = Column(String(50), nullable=False, default="Andhra Pradesh")
    district = Column(String(50), nullable=False)
    crop = Column(String(50), nullable=False)
    season = Column(String(50), nullable=False, default="Kharif 2026")
    sum_insured_per_acre = Column(Float, nullable=False, default=25000.0)
    maximum_eligible_damage_percent = Column(Float, nullable=False, default=100.0)
    minimum_damage_percent = Column(Float, nullable=False, default=10.0)
    effective_from = Column(String(20), nullable=False, default="2026-06-01")
    effective_to = Column(String(20), nullable=False, default="2026-11-30")
    rules_json = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)

    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)
