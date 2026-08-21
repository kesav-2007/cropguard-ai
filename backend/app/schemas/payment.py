import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict

class PaymentCreateRequest(BaseModel):
    paymentMethod: Optional[str] = Field("SIMULATED_DIRECT_BENEFIT_TRANSFER")

class PaymentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: int
    paymentId: str = Field(..., validation_alias="payment_id", serialization_alias="paymentId")
    claimId: str = Field(..., validation_alias="claim_id", serialization_alias="claimId")
    farmerId: str = Field(..., validation_alias="farmer_id", serialization_alias="farmerId")
    amount: float
    currency: str = Field("INR")
    status: str
    paymentMethod: str = Field(..., validation_alias="payment_method", serialization_alias="paymentMethod")
    transactionReference: Optional[str] = Field(None, validation_alias="transaction_reference", serialization_alias="transactionReference")
    initiatedAt: datetime.datetime = Field(..., validation_alias="initiated_at", serialization_alias="initiatedAt")
    processedAt: Optional[datetime.datetime] = Field(None, validation_alias="processed_at", serialization_alias="processedAt")
    failureReason: Optional[str] = Field(None, validation_alias="failure_reason", serialization_alias="failureReason")
    createdAt: datetime.datetime = Field(..., validation_alias="created_at", serialization_alias="createdAt")
    updatedAt: datetime.datetime = Field(..., validation_alias="updated_at", serialization_alias="updatedAt")

class PaymentProcessResponse(BaseModel):
    paymentId: str
    claimId: str
    amount: float
    currency: str
    status: str
    transactionReference: Optional[str] = None
    processedAt: Optional[datetime.datetime] = None
