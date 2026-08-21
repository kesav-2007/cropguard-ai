import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.database import Base

class Claim(Base):
    __tablename__ = "claims"

    id = Column(Integer, primary_key=True, index=True)
    claim_id = Column(String(50), unique=True, index=True, nullable=False)
    farmer_id = Column(String(50), ForeignKey("farmers.farmer_id"), nullable=False, index=True)
    survey_number = Column(String(100), nullable=False)
    crop = Column(String(50), nullable=False)
    cultivated_area_acres = Column(Float, nullable=False)
    damage_type = Column(String(50), nullable=False)
    damage_date = Column(String(20), nullable=False)
    status = Column(String(50), default="REGISTERED", nullable=False, index=True)

    # Future GIS / Satellite preparation fields (Phase 2+)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    field_geojson = Column(Text, nullable=True)
    satellite_ref = Column(String(100), nullable=True)

    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    farmer = relationship("Farmer", back_populates="claims")
