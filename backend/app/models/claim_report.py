import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from app.database import Base

class ClaimReport(Base):
    __tablename__ = "claim_reports"

    id = Column(Integer, primary_key=True, index=True)
    claim_id = Column(String(50), ForeignKey("claims.claim_id"), nullable=False, index=True)
    report_version = Column(Integer, default=1, nullable=False)
    final_decision = Column(String(50), default="PENDING_OFFICER_DECISION", nullable=False)
    pdf_status = Column(String(50), default="GENERATED", nullable=False)
    
    generated_at = Column(DateTime, default=datetime.datetime.utcnow)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)
