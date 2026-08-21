import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, JSON, Boolean
from sqlalchemy.orm import relationship
from app.database import Base

class AIAssessment(Base):
    __tablename__ = "ai_assessments"

    id = Column(Integer, primary_key=True, index=True)
    claim_id = Column(String(50), ForeignKey("claims.claim_id"), index=True, nullable=False)
    severity = Column(String(20), nullable=False)           # LOW, MODERATE, HIGH, INCONCLUSIVE
    evidence_summary = Column(JSON, default=list)            # List of summary bullet strings
    consistency = Column(String(20), nullable=False)         # LOW, MODERATE, HIGH
    recommended_action = Column(String(50), nullable=False)  # NO_ACTION, OFFICER_REVIEW, FIELD_VERIFICATION, DRONE_VERIFICATION
    limitations = Column(JSON, default=list)                 # List of limitations bullets
    confidence = Column(Float, nullable=False)               # 0.0 to 1.0 AI interpretation confidence
    model = Column(String(50), default="gemini-1.5-flash")

    # Phase 3.5 Mode Field
    is_demo = Column(Boolean, default=False, nullable=False)

    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    claim = relationship("Claim", backref="ai_assessments")
