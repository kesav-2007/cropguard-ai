import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base

class DroneVerification(Base):
    __tablename__ = "drone_verifications"

    id = Column(Integer, primary_key=True, index=True)
    claim_id = Column(String(50), ForeignKey("claims.claim_id"), index=True, nullable=False)
    status = Column(String(50), default="REQUESTED", nullable=False)
    # Statuses: NOT_REQUIRED, REQUESTED, IN_PROGRESS, UPLOADED, PROCESSING, COMPLETED, FAILED
    requested_at = Column(DateTime, default=datetime.datetime.utcnow)
    requested_by = Column(String(100), default="District Agricultural Officer")
    priority = Column(String(20), default="MEDIUM", nullable=False)  # LOW, MEDIUM, HIGH, URGENT
    reason = Column(String(255), nullable=True)
    completed_at = Column(DateTime, nullable=True)

    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    claim = relationship("Claim", backref="drone_verifications")
