import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from app.database import Base

class PaymentTransaction(Base):
    __tablename__ = "payment_transactions"

    id = Column(Integer, primary_key=True, index=True)
    payment_id = Column(String(50), unique=True, nullable=False, index=True)
    claim_id = Column(String(50), ForeignKey("claims.claim_id"), nullable=False, index=True)
    farmer_id = Column(String(50), ForeignKey("farmers.farmer_id"), nullable=False)
    payout_calculation_id = Column(Integer, ForeignKey("payout_calculations.id"), nullable=True)

    amount = Column(Float, nullable=False)
    currency = Column(String(10), nullable=False, default="INR")
    status = Column(String(50), nullable=False, default="PAYMENT_PENDING", index=True)
    payment_method = Column(String(50), nullable=False, default="SIMULATED_DIRECT_BENEFIT_TRANSFER")
    payment_provider = Column(String(50), nullable=False, default="MOCK_GATEWAY")
    transaction_reference = Column(String(100), nullable=True)
    provider_reference = Column(String(100), nullable=True)

    initiated_at = Column(DateTime, default=datetime.datetime.utcnow)
    processed_at = Column(DateTime, nullable=True)
    failure_reason = Column(Text, nullable=True)
    metadata_json = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    @property
    def transaction_id(self) -> str:
        return self.payment_id
