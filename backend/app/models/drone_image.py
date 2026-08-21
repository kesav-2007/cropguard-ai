import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, JSON, Boolean
from sqlalchemy.orm import relationship
from app.database import Base

class DroneImage(Base):
    __tablename__ = "drone_images"

    id = Column(Integer, primary_key=True, index=True)
    drone_id = Column(String(50), unique=True, index=True, nullable=True)
    claim_id = Column(String(50), ForeignKey("claims.claim_id"), index=True, nullable=False)
    verification_id = Column(Integer, ForeignKey("drone_verifications.id"), nullable=True)
    filename = Column(String(255), nullable=False)
    file_type = Column(String(50), nullable=False)  # JPG, JPEG, PNG, GeoTIFF
    file_size = Column(Integer, nullable=False)     # Bytes
    capture_date = Column(String(50), nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    altitude = Column(Float, nullable=True)
    resolution_cm = Column(Float, nullable=True)
    image_width = Column(Integer, nullable=True)
    image_height = Column(Integer, nullable=True)
    is_orthomosaic = Column(Boolean, default=False)
    is_georeferenced = Column(Boolean, default=False)
    crs = Column(String(50), nullable=True)
    file_path = Column(String(500), nullable=False)
    processing_status = Column(String(50), default="UPLOADED")  # UPLOADED, PROCESSED, FAILED
    processing_error = Column(String(255), nullable=True)
    quality_score = Column(Float, nullable=True)
    quality_label = Column(String(50), nullable=True)
    affected_percentage = Column(Float, nullable=True)
    vegetation_indicator = Column(Float, nullable=True)
    is_demo = Column(Boolean, default=False)
    metadata_json = Column(JSON, default=dict)

    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    claim = relationship("Claim", backref="drone_images")
    verification = relationship("DroneVerification", backref="drone_images")
