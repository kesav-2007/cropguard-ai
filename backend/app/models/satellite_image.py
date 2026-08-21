import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, JSON, Boolean
from sqlalchemy.orm import relationship
from app.database import Base

class SatelliteImage(Base):
    __tablename__ = "satellite_images"

    id = Column(Integer, primary_key=True, index=True)
    claim_id = Column(String(50), ForeignKey("claims.claim_id"), index=True, nullable=False)
    satellite = Column(String(50), nullable=False)  # SENTINEL_1 or SENTINEL_2
    acquisition_date = Column(String(50), nullable=False)
    cloud_percentage = Column(Float, nullable=True)
    image_type = Column(String(20), nullable=False)  # BEFORE or AFTER
    image_reference = Column(String(255), nullable=False)
    thumbnail_url = Column(String(500), nullable=True)
    bbox = Column(JSON, nullable=True)
    metadata_json = Column(JSON, nullable=True)

    # Phase 3.5 Provenance & Mode Fields
    data_source = Column(String(100), default="COPERNICUS_CDSE")
    product_id = Column(String(150), nullable=True)
    is_demo = Column(Boolean, default=False, nullable=False)
    processing_status = Column(String(50), default="AVAILABLE")
    processing_error = Column(String(255), nullable=True)

    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    claim = relationship("Claim", backref="satellite_images")
