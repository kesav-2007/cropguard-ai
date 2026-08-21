import datetime
from sqlalchemy import Column, Integer, String, DateTime, Text
from app.database import Base

class SMSMessage(Base):
    __tablename__ = "sms_messages"

    id = Column(Integer, primary_key=True, index=True)
    phone = Column(String(15), index=True, nullable=False)
    message = Column(Text, nullable=False)
    status = Column(String(20), default="SIMULATED", nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
