import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, JSON, Boolean
from sqlalchemy.orm import relationship
from app.database import Base

class SatelliteAnalysis(Base):
    __tablename__ = "satellite_analyses"

    id = Column(Integer, primary_key=True, index=True)
    claim_id = Column(String(50), ForeignKey("claims.claim_id"), index=True, nullable=False)
    analysis_type = Column(String(20), nullable=False)  # NDVI or FLOOD
    satellite = Column(String(50), nullable=False)      # SENTINEL_2 or SENTINEL_1
    before_date = Column(String(50), nullable=False)
    after_date = Column(String(50), nullable=False)
    field_area_acres = Column(Float, nullable=False)
    mean_before = Column(Float, nullable=False)
    mean_after = Column(Float, nullable=False)
    change_value = Column(Float, nullable=False)
    change_percent = Column(Float, nullable=False)
    metadata_json = Column(JSON, default=dict)

    # Phase 3.5 Provenance & Threshold Fields
    data_source = Column(String(100), default="COPERNICUS_CDSE")
    product_id = Column(String(150), nullable=True)
    is_demo = Column(Boolean, default=False, nullable=False)
    processing_status = Column(String(50), default="COMPLETED")
    thresholds_json = Column(JSON, nullable=True)
    provenance_json = Column(JSON, nullable=True)

    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    claim = relationship("Claim", backref="satellite_analyses")
