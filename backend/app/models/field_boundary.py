import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.database import Base

class FieldBoundary(Base):
    __tablename__ = "field_boundaries"

    id = Column(Integer, primary_key=True, index=True)
    claim_id = Column(String(50), ForeignKey("claims.claim_id"), unique=True, index=True, nullable=False)
    geometry = Column(JSON, nullable=False)
    area_acres = Column(Float, nullable=False)

    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    claim = relationship("Claim", backref="field_boundary", uselist=False)
