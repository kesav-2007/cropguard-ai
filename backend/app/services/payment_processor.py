import uuid
import datetime
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from app.config import settings

class PaymentProvider(ABC):
    """
    Abstract Payment Provider interface ensuring clean separation between
    demonstration mock gateway and future live banking integration.
    """
    @abstractmethod
    def initiate_payment(self, claim_id: str, amount: float, farmer_id: str, payment_method: str) -> Dict[str, Any]:
        pass

    @abstractmethod
    def execute_payment(self, payment_id: str, claim_id: str, amount: float) -> Dict[str, Any]:
        pass

    @abstractmethod
    def cancel_payment(self, payment_id: str) -> Dict[str, Any]:
        pass

class MockPaymentProvider(PaymentProvider):
    """
    Simulated Mock Direct Benefit Transfer Payment Gateway for Andhra Pradesh Farmers.
    100% demonstration / sandbox mode — NO REAL MONEY MOVEMENT.
    """
    def initiate_payment(self, claim_id: str, amount: float, farmer_id: str, payment_method: str) -> Dict[str, Any]:
        provider_ref = f"MOCK-INIT-{uuid.uuid4().hex[:6].upper()}"
        return {
            "success": True,
            "provider": "MOCK_GATEWAY",
            "provider_reference": provider_ref,
            "status": "PAYMENT_INITIATED"
        }

    def execute_payment(self, payment_id: str, claim_id: str, amount: float) -> Dict[str, Any]:
        is_success = getattr(settings, "MOCK_PAYMENT_SUCCESS", True)
        simulation_mode = getattr(settings, "PAYMENT_SIMULATION_MODE", "success").lower()

        if not is_success or simulation_mode == "failure":
            return {
                "success": False,
                "status": "PAYMENT_FAILED",
                "transaction_reference": None,
                "failure_reason": "SIMULATED_BANK_GATEWAY_TIMEOUT: Electronic funds transfer gateway timeout in mock simulation mode."
            }

        tx_ref = f"SIM-TXN-2026-{uuid.uuid4().hex[:6].upper()}"
        return {
            "success": True,
            "status": "PAYMENT_PROCESSED",
            "transaction_reference": tx_ref,
            "processed_at": datetime.datetime.utcnow(),
            "failure_reason": None
        }

    def cancel_payment(self, payment_id: str) -> Dict[str, Any]:
        return {
            "success": True,
            "status": "CANCELLED",
            "cancelled_at": datetime.datetime.utcnow()
        }

class FutureRealPaymentProvider(PaymentProvider):
    """
    Stub interface for future production banking payment gateway integration.
    """
    def initiate_payment(self, claim_id: str, amount: float, farmer_id: str, payment_method: str) -> Dict[str, Any]:
        raise NotImplementedError("Real bank payment gateway credentials not configured. Please set PAYMENT_MODE=mock.")

    def execute_payment(self, payment_id: str, claim_id: str, amount: float) -> Dict[str, Any]:
        raise NotImplementedError("Real bank payment gateway credentials not configured. Please set PAYMENT_MODE=mock.")

    def cancel_payment(self, payment_id: str) -> Dict[str, Any]:
        raise NotImplementedError("Real bank payment gateway credentials not configured. Please set PAYMENT_MODE=mock.")

def get_payment_provider() -> PaymentProvider:
    mode = getattr(settings, "PAYMENT_MODE", "mock").lower()
    if mode == "real":
        return FutureRealPaymentProvider()
    return MockPaymentProvider()

# Backward compatible legacy function reference
def execute_simulated_payment(payment_id: str, claim_id: str, amount: float) -> Dict[str, Any]:
    provider = get_payment_provider()
    return provider.execute_payment(payment_id, claim_id, amount)
