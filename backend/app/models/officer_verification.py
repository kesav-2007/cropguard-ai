import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.database import Base

class OfficerVerification(Base):
    __tablename__ = "officer_verifications"

    id = Column(Integer, primary_key=True, index=True)
    claim_id = Column(String(50), ForeignKey("claims.claim_id"), unique=True, nullable=False, index=True)
    officer_id = Column(String(50), nullable=False, default="OFFICER-AP-001")
    verified_area_acres = Column(Float, nullable=False)
    verified_damage_percent = Column(Float, nullable=False)
    verification_method = Column(String(50), nullable=False, default="SATELLITE_DRONE_FIELD")
    remarks = Column(Text, nullable=True)

    verified_at = Column(DateTime, default=datetime.datetime.utcnow)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)
