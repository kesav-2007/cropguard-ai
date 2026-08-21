from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any

@dataclass
class SatelliteSearchQuery:
    geojson_polygon: Dict[str, Any]
    start_date: str
    end_date: str
    satellite: str = "SENTINEL_2"  # SENTINEL_1 or SENTINEL_2
    max_cloud_percentage: float = 30.0

@dataclass
class SatelliteSceneMetadata:
    id: str
    title: str
    satellite: str  # SENTINEL_1 or SENTINEL_2
    acquisition_date: str
    cloud_percentage: Optional[float]
    image_reference: str
    thumbnail_url: Optional[str]
    bbox: List[float]
    metadata_json: Dict[str, Any] = field(default_factory=dict)
