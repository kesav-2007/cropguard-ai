from abc import ABC, abstractmethod
from typing import List, Optional
from app.services.satellite.models import SatelliteSearchQuery, SatelliteSceneMetadata

class SatelliteService(ABC):
    """Abstract Base Class for Satellite Imagery Data Providers."""

    @abstractmethod
    def search_imagery(self, query: SatelliteSearchQuery) -> List[SatelliteSceneMetadata]:
        """Search available satellite scenes matching polygon, date range, and cloud constraints."""
        pass

    @abstractmethod
    def get_metadata(self, image_reference: str) -> Optional[SatelliteSceneMetadata]:
        """Fetch metadata for a specific satellite scene reference ID."""
        pass
