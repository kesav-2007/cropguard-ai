class SatelliteServiceError(Exception):
    """Base exception for Satellite Data Provider Service."""
    pass

class SatelliteAuthError(SatelliteServiceError):
    """Raised when authentication with Copernicus/Satellite provider fails."""
    pass

class SatelliteTimeoutError(SatelliteServiceError):
    """Raised when Satellite API request times out."""
    pass

class NoSatelliteDataFoundError(SatelliteServiceError):
    """Raised when no suitable satellite scene matches spatial/temporal bounds."""
    pass
