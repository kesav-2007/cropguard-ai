from app.routes.farmers import router as farmers_router
from app.routes.claims import router as claims_router
from app.routes.ivr import router as ivr_router
from app.routes.sms import router as sms_router
from app.routes.officer import router as officer_router
from app.routes.field_boundary import router as field_boundary_router
from app.routes.satellite import router as satellite_router
from app.routes.analysis import router as analysis_router
from app.routes.drone import router as drone_router

__all__ = [
    "farmers_router",
    "claims_router",
    "ivr_router",
    "sms_router",
    "officer_router",
    "field_boundary_router",
    "satellite_router",
    "analysis_router",
    "drone_router"
]
