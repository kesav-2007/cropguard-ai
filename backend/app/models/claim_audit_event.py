import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from app.database import Base

class ClaimAuditEvent(Base):
    __tablename__ = "claim_audit_events"

    id = Column(Integer, primary_key=True, index=True)
    claim_id = Column(String(50), ForeignKey("claims.claim_id"), nullable=False, index=True)
    actor_id = Column(String(50), nullable=False, default="OFFICER-AP-001")
    actor_role = Column(String(50), nullable=False, default="AGRICULTURAL_OFFICER")
    action = Column(String(100), nullable=False)
    previous_status = Column(String(50), nullable=True)
    new_status = Column(String(50), nullable=True)
    calculation_version = Column(Integer, nullable=True)
    details_json = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.datetime.utcnow, index=True)
