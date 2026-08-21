import datetime
from sqlalchemy import Column, Integer, String, DateTime, JSON
from app.database import Base

class IVRSession(Base):
    __tablename__ = "ivr_sessions"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(100), unique=True, index=True, nullable=False)
    phone = Column(String(15), index=True, nullable=False)
    farmer_id = Column(String(50), nullable=True)
    current_state = Column(String(50), default="MAIN_MENU", nullable=False)
    session_data = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)
