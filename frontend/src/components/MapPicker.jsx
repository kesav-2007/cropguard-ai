import React, { useEffect, useState, useRef } from 'react';
import { MapPin, Info, Trash2, CheckCircle, Search, Layers, Compass } from 'lucide-react';

const AP_LOCATIONS = {
  "Eluru": [16.8042, 81.2589],
  "Bhimadole": [16.8123, 81.2650],
  "Tadepalligudem": [16.8321, 81.5274],
  "Tenali": [16.2431, 80.6482],
  "Gudivada": [16.4392, 80.9981],
  "Nandyal": [15.4782, 78.4862],
  "Anantapur": [14.6819, 77.6006],
  "Kakinada": [16.9891, 82.2475]
};

export default function MapPicker({ latitude, longitude, existingGeometry, onBoundarySave, readonly = false }) {
  const defaultLat = latitude || 16.8042;
  const defaultLng = longitude || 81.2589;
  const [polygonCoords, setPolygonCoords] = useState([]);
  const [calculatedArea, setCalculatedArea] = useState(0);
  const [isDrawing, setIsDrawing] = useState(false);
  const [searchLocation, setSearchLocation] = useState('Eluru');
  const mapRef = useRef(null);
  const layerGroupRef = useRef(null);

  useEffect(() => {
    if (existingGeometry && existingGeometry.coordinates && existingGeometry.coordinates[0]) {
      const ring = existingGeometry.coordinates[0];
      // Convert [lng, lat] to Leaflet [lat, lng]
      const leafletPts = ring.map(pt => [pt[1], pt[0]]);
      setPolygonCoords(leafletPts);
      calculateAreaAcres(leafletPts);
    }
  }, [existingGeometry]);

  const calculateAreaAcres = (pts) => {
    if (!pts || pts.length < 3) {
      setCalculatedArea(0);
      return 0;
    }
    // Shoelace formula in meters
    const EARTH_RADIUS = 6371000;
    const avgLatRad = (pts.reduce((sum, p) => sum + p[0], 0) / pts.length) * (Math.PI / 180);
    const cosLat = Math.cos(avgLatRad);

    const xy = pts.map(p => [
      EARTH_RADIUS * (p[1] * Math.PI / 180) * cosLat,
      EARTH_RADIUS * (p[0] * Math.PI / 180)
    ]);

    let areaSqM = 0;
    for (let i = 0; i < xy.length - 1; i++) {
      areaSqM += (xy[i][0] * xy[i + 1][1] - xy[i + 1][0] * xy[i][1]);
    }
    areaSqM = Math.abs(areaSqM) / 2.0;
    const acres = parseFloat((areaSqM / 4046.856).toFixed(2));
    setCalculatedArea(acres);
    return acres;
  };

  useEffect(() => {
    if (typeof window !== 'undefined' && window.L) {
      const container = document.getElementById('leaflet-map-container');
      if (container && !container._leaflet_id) {
        const map = window.L.map('leaflet-map-container').setView([defaultLat, defaultLng], 14);
        mapRef.current = map;

        window.L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
          attribution: '&copy; OpenStreetMap contributors (Andhra Pradesh GIS)'
        }).addTo(map);

        const layerGroup = window.L.layerGroup().addTo(map);
        layerGroupRef.current = layerGroup;

        // Render existing polygon if present
        if (existingGeometry && existingGeometry.coordinates && existingGeometry.coordinates[0]) {
          const ring = existingGeometry.coordinates[0];
          const leafletPts = ring.map(pt => [pt[1], pt[0]]);
          window.L.polygon(leafletPts, { color: '#16a34a', fillColor: '#22c55e', fillOpacity: 0.35, weight: 3 }).addTo(layerGroup);
          map.fitBounds(window.L.polygon(leafletPts).getBounds());
        }

        if (!readonly) {
          map.on('click', (e) => {
            setPolygonCoords((prev) => {
              const newPts = [...prev, [e.latlng.lat, e.latlng.lng]];
              layerGroup.clearLayers();

              // Draw point markers and polygon outline
              newPts.forEach((pt, idx) => {
                window.L.circleMarker(pt, { radius: 5, color: '#15803d', fillColor: '#86efac', fillOpacity: 1 }).addTo(layerGroup);
              });

              if (newPts.length >= 3) {
                const poly = window.L.polygon(newPts, { color: '#16a34a', fillColor: '#22c55e', fillOpacity: 0.35, weight: 3 }).addTo(layerGroup);
              } else if (newPts.length === 2) {
                window.L.polyline(newPts, { color: '#16a34a', weight: 2 }).addTo(layerGroup);
              }

              const acres = calculateAreaAcres(newPts);
              return newPts;
            });
          });
        }
      }
    }
  }, []);

  const handleLocationJump = (locName) => {
    setSearchLocation(locName);
    const coords = AP_LOCATIONS[locName];
    if (coords && mapRef.current) {
      mapRef.current.setView(coords, 14);
    }
  };

  const handleClearPolygon = () => {
    setPolygonCoords([]);
    setCalculatedArea(0);
    if (layerGroupRef.current) {
      layerGroupRef.current.clearLayers();
    }
  };

  const handleSavePolygon = () => {
    if (polygonCoords.length < 3) {
      alert("Please click at least 3 points on the map to define a valid field boundary polygon.");
      return;
    }

    // Convert Leaflet [lat, lng] to GeoJSON [lng, lat] and close outer ring
    const closedRing = polygonCoords.map(pt => [parseFloat(pt[1].toFixed(5)), parseFloat(pt[0].toFixed(5))]);
    if (closedRing[0][0] !== closedRing[closedRing.length - 1][0] || closedRing[0][1] !== closedRing[closedRing.length - 1][1]) {
      closedRing.push(closedRing[0]);
    }

    const geoJsonPolygon = {
      type: "Polygon",
      coordinates: [closedRing]
    };

    if (onBoundarySave) {
      onBoundarySave(geoJsonPolygon, calculatedArea);
    }
  };

  return (
    <div className="bg-slate-50 p-4 sm:p-5 rounded-2xl border border-slate-200 shadow-sm space-y-3">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
        <label className="text-xs font-bold text-slate-800 flex items-center space-x-1.5">
          <Layers className="w-4 h-4 text-agri-600" />
          <span>Farm Field Boundary GIS Map (Phase 2 Sentinel Satellite Area Mapping)</span>
        </label>
        <div className="flex items-center space-x-2">
          <span className="text-xs bg-emerald-100 text-emerald-900 font-extrabold px-2.5 py-1 rounded-full border border-emerald-300">
            Area: {calculatedArea} Acres
          </span>
        </div>
      </div>

      {!readonly && (
        <div className="flex flex-wrap items-center justify-between gap-2 pt-1">
          <div className="flex items-center space-x-1 text-xs">
            <Compass className="w-3.5 h-3.5 text-slate-500" />
            <span className="text-slate-600 font-medium">Quick Location:</span>
            <select
              value={searchLocation}
              onChange={(e) => handleLocationJump(e.target.value)}
              className="bg-white border border-slate-300 rounded px-2 py-1 text-xs font-semibold"
            >
              {Object.keys(AP_LOCATIONS).map((loc) => (
                <option key={loc} value={loc}>{loc}</option>
              ))}
            </select>
          </div>

          <div className="flex items-center space-x-2">
            <button
              type="button"
              onClick={handleClearPolygon}
              className="px-2.5 py-1 rounded bg-rose-100 hover:bg-rose-200 text-rose-800 text-xs font-semibold flex items-center space-x-1"
            >
              <Trash2 className="w-3.5 h-3.5" />
              <span>Clear Map</span>
            </button>

            {onBoundarySave && (
              <button
                type="button"
                onClick={handleSavePolygon}
                disabled={polygonCoords.length < 3}
                className="px-3 py-1 rounded bg-agri-600 hover:bg-agri-700 disabled:opacity-40 text-white text-xs font-bold shadow flex items-center space-x-1"
              >
                <CheckCircle className="w-3.5 h-3.5" />
                <span>Save Field Boundary</span>
              </button>
            )}
          </div>
        </div>
      )}

      {/* Map Container */}
      <div
        id="leaflet-map-container"
        className="w-full h-64 sm:h-72 rounded-xl border border-slate-300 overflow-hidden shadow-inner bg-slate-200 relative z-10"
      ></div>

      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center text-[11px] text-slate-500 pt-1 gap-1">
        <p className="flex items-center">
          <Info className="w-3.5 h-3.5 text-blue-500 mr-1 flex-shrink-0" />
          Click at least 3 points around your crop field boundary to form a polygon.
        </p>
        <span className="font-mono text-[10px] text-slate-400">
          Points: {polygonCoords.length}
        </span>
      </div>
    </div>
  );
}
