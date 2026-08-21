from abc import ABC, abstractmethod
from typing import Dict, Any

class AIProvider(ABC):
    """Abstract interface for AI analysis providers (Prepared for Phase 4)."""

    @abstractmethod
    def evaluate_claim_evidence(self, evidence_data: Dict[str, Any]) -> Dict[str, Any]:
        """Evaluates structured evidence (NDVI, water affected area, field size) and returns analysis report."""
        pass
