import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, JSON, Boolean
from sqlalchemy.orm import relationship
from app.database import Base

class DroneAnalysis(Base):
    __tablename__ = "drone_analyses"

    id = Column(Integer, primary_key=True, index=True)
    claim_id = Column(String(50), ForeignKey("claims.claim_id"), index=True, nullable=False)
    image_id = Column(Integer, ForeignKey("drone_images.id"), nullable=False)
    analysis_type = Column(String(50), default="RGB_VEGETATION_INDICATOR")
    field_area_acres = Column(Float, nullable=True)
    vegetation_area_acres = Column(Float, nullable=True)
    potentially_affected_area_acres = Column(Float, nullable=True)
    water_indicator_area_acres = Column(Float, nullable=True)
    vegetation_percentage = Column(Float, nullable=False)
    affected_percentage = Column(Float, nullable=False)
    water_percentage = Column(Float, default=0.0)
    analysis_method = Column(String(100), default="Visible Green Vegetation Index (VGI / ExG)")
    thresholds_json = Column(JSON, default=dict)
    provenance_json = Column(JSON, default=dict)
    is_demo = Column(Boolean, default=False)
    processing_status = Column(String(50), default="COMPLETED")

    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    claim = relationship("Claim", backref="drone_analyses")
    image = relationship("DroneImage", backref="drone_analyses")
