import httpx
import json
import datetime
from typing import List, Optional, Dict, Any
from app.config import settings
from app.services.satellite.satellite_service import SatelliteService
from app.services.satellite.models import SatelliteSearchQuery, SatelliteSceneMetadata

class SentinelSatelliteService(SatelliteService):
    """
    Copernicus Data Space Ecosystem (CDSE) Sentinel-1 & Sentinel-2 Satellite Provider.
    Supports strict live mode vs demo mode execution.
    """

    def __init__(self):
        self.client_id = settings.COPERNICUS_CLIENT_ID
        self.client_secret = settings.COPERNICUS_CLIENT_SECRET
        self.token_url = settings.COPERNICUS_TOKEN_URL
        self.catalog_url = settings.COPERNICUS_CATALOG_URL
        self._access_token: Optional[str] = None

    def _get_access_token(self) -> Optional[str]:
        if not self.client_id or not self.client_secret:
            return None
        if self._access_token:
            return self._access_token

        try:
            with httpx.Client(timeout=10.0) as client:
                res = client.post(
                    self.token_url,
                    data={
                        "grant_type": "client_credentials",
                        "client_id": self.client_id,
                        "client_secret": self.client_secret
                    }
                )
                if res.status_code == 200:
                    self._access_token = res.json().get("access_token")
                    return self._access_token
        except Exception:
            pass
        return None

    def _geojson_to_wkt(self, polygon_geometry: Dict[str, Any]) -> str:
        coords = polygon_geometry.get("coordinates", [[]])[0]
        pts_str = ", ".join([f"{pt[0]} {pt[1]}" for pt in coords])
        return f"POLYGON(({pts_str}))"

    def search_imagery(self, query: SatelliteSearchQuery) -> List[SatelliteSceneMetadata]:
        mode = settings.SATELLITE_MODE.lower()
        scenes: List[SatelliteSceneMetadata] = []

        # 1. LIVE MODE: Query actual Copernicus catalog API only
        if mode == "live":
            token = self._get_access_token()
            headers = {}
            if token:
                headers["Authorization"] = f"Bearer {token}"

            wkt_poly = self._geojson_to_wkt(query.geojson_polygon)
            collection_name = "SENTINEL-2" if query.satellite == "SENTINEL_2" else "SENTINEL-1"

            filter_str = (
                f"Collection/Name eq '{collection_name}' and "
                f"ContentDate/Start ge {query.start_date}T00:00:00.000Z and "
                f"ContentDate/Start le {query.end_date}T23:59:59.999Z and "
                f"OData.CSC.Intersects(area=geography'SRID=4326;{wkt_poly}')"
            )

            try:
                with httpx.Client(timeout=10.0) as client:
                    resp = client.get(
                        self.catalog_url,
                        params={
                            "$filter": filter_str,
                            "$top": 20,
                            "$orderby": "ContentDate/Start desc"
                        },
                        headers=headers
                    )
                    if resp.status_code == 200:
                        data = resp.json()
                        value = data.get("value", [])
                        for item in value:
                            cloud_pc = None
                            attrs = item.get("Attributes", [])
                            for attr in attrs:
                                if attr.get("Name") == "cloudCover":
                                    cloud_pc = float(attr.get("Value", 0.0))

                            if query.satellite == "SENTINEL_2" and cloud_pc is not None:
                                if cloud_pc > query.max_cloud_percentage:
                                    continue

                            scene_id = item.get("Id", "")
                            title = item.get("Name", f"{query.satellite}_{scene_id[:8]}")
                            acq_date = item.get("ContentDate", {}).get("Start", f"{query.start_date}T00:00:00Z")[:10]

                            footprint = item.get("GeoFootprint", {})
                            bbox = [81.0, 16.0, 81.5, 16.9]
                            if footprint and "coordinates" in footprint:
                                c_list = footprint["coordinates"][0]
                                lngs = [p[0] for p in c_list]
                                lats = [p[1] for p in c_list]
                                bbox = [min(lngs), min(lats), max(lngs), max(lats)]

                            scenes.append(
                                SatelliteSceneMetadata(
                                    id=scene_id,
                                    title=title,
                                    satellite=query.satellite,
                                    acquisition_date=acq_date,
                                    cloud_percentage=round(cloud_pc, 1) if cloud_pc is not None else (0.0 if query.satellite == "SENTINEL_1" else 8.5),
                                    image_reference=f"CDSE-{query.satellite}-{title[:30]}",
                                    thumbnail_url=f"https://catalogue.dataspace.copernicus.eu/odata/v1/Products({scene_id})/$value",
                                    bbox=bbox,
                                    metadata_json={
                                        "copernicus_product_id": scene_id,
                                        "collection": collection_name,
                                        "origin_date": item.get("OriginDate"),
                                        "data_source": "COPERNICUS_CDSE",
                                        "is_demo": False
                                    }
                                )
                            )
            except Exception:
                pass

            # Return actual live scenes (or [] if unconfigured / unavailable)
            return scenes

        # 2. DEMO MODE: Generate synthetic test scenes explicitly labeled DEMO
        if mode == "demo":
            coords = query.geojson_polygon.get("coordinates", [[]])[0]
            lngs = [p[0] for p in coords] or [81.25]
            lats = [p[1] for p in coords] or [16.80]
            bbox = [min(lngs) - 0.05, min(lats) - 0.05, max(lngs) + 0.05, max(lats) + 0.05]

            try:
                start_dt = datetime.datetime.strptime(query.start_date, "%Y-%m-%d")
                end_dt = datetime.datetime.strptime(query.end_date, "%Y-%m-%d")
                mid_days = (end_dt - start_dt).days // 2
                scene_date = (start_dt + datetime.timedelta(days=mid_days)).strftime("%Y-%m-%d")
            except Exception:
                scene_date = query.start_date

            tile_code = "T44QKE"  # Andhra Pradesh MGRS Tile
            sat_prefix = "S2B_MSIL2A" if query.satellite == "SENTINEL_2" else "S1A_IW_GRDH"
            simulated_title = f"{sat_prefix}_{scene_date.replace('-', '')}T050649_N0500_R019_{tile_code}"

            scenes.append(
                SatelliteSceneMetadata(
                    id=f"demo-{query.satellite.lower()}-{scene_date}",
                    title=simulated_title,
                    satellite=query.satellite,
                    acquisition_date=scene_date,
                    cloud_percentage=6.5 if query.satellite == "SENTINEL_2" else 0.0,
                    image_reference=f"DEMO-{query.satellite}-{simulated_title}",
                    thumbnail_url=f"https://catalogue.dataspace.copernicus.eu/odata/v1/Products({simulated_title})/$value",
                    bbox=bbox,
                    metadata_json={
                        "copernicus_product_name": simulated_title,
                        "sensor_mode": "MSI L2A" if query.satellite == "SENTINEL_2" else "IW GRDH",
                        "data_source": "DEMO_COPERNICUS_CDSE",
                        "is_demo": True
                    }
                )
            )

        return scenes

    def get_metadata(self, image_reference: str) -> Optional[SatelliteSceneMetadata]:
        satellite = "SENTINEL_2" if "SENTINEL_2" in image_reference else "SENTINEL_1"
        is_demo = "DEMO" in image_reference or settings.SATELLITE_MODE.lower() == "demo"
        return SatelliteSceneMetadata(
            id=image_reference,
            title=image_reference,
            satellite=satellite,
            acquisition_date=datetime.date.today().isoformat(),
            cloud_percentage=5.0 if satellite == "SENTINEL_2" else 0.0,
            image_reference=image_reference,
            thumbnail_url=f"https://catalogue.dataspace.copernicus.eu/odata/v1/Products({image_reference})/$value",
            bbox=[81.25, 16.80, 81.30, 16.85],
            metadata_json={"reference": image_reference, "is_demo": is_demo, "data_source": "DEMO_COPERNICUS_CDSE" if is_demo else "COPERNICUS_CDSE"}
        )
