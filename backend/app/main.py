from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from app.config import settings
from app.database import engine, Base
from app.middleware import SecurityHeadersAndTracingMiddleware

from app.routes.farmers import router as farmers_router
from app.routes.claims import router as claims_router
from app.routes.ivr import router as ivr_router
from app.routes.sms import router as sms_router
from app.routes.officer import router as officer_router
from app.routes.field_boundary import router as field_boundary_router
from app.routes.satellite import router as satellite_router
from app.routes.analysis import router as analysis_router
from app.routes.drone import router as drone_router
from app.routes.policy import router as policy_router
from app.routes.payout import router as payout_router
from app.routes.report import router as report_router
from app.routes.payment import router as payment_router
from app.routes.auth import router as auth_router
from app.routes.admin import router as admin_router
from app.routes.health import router as health_router

# Create database tables automatically
Base.metadata.create_all(bind=engine)

try:
    from seed_data import seed_database
    seed_database()
except Exception as e:
    print(f"Startup seed notice: {e}")

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Backend API for AI-Based Crop Insurance Claim Verification System for Andhra Pradesh Farmers",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url=f"{settings.API_V1_STR}/docs",
    redoc_url=f"{settings.API_V1_STR}/redoc"
)

# Custom Security Headers & Request Tracing Middleware
app.add_middleware(SecurityHeadersAndTracingMiddleware)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from app.services.ai.gemini_provider import GeminiProvider

# Legacy Health Check Endpoints
@app.get("/api/health/legacy", tags=["Health"])
def legacy_health_check():
    provider = GeminiProvider()
    conn = provider.test_connection()
    return {
        "status": "ok",
        "service": "crop-insurance-backend",
        "version": settings.VERSION,
        "gemini_configured": conn.get("configured", False)
    }

@app.get("/api/health/gemini", tags=["Health"])
def gemini_health_check():
    provider = GeminiProvider()
    return provider.test_connection()

# Register Routers
app.include_router(health_router, prefix=settings.API_V1_STR)
app.include_router(auth_router, prefix=settings.API_V1_STR)
app.include_router(admin_router, prefix=settings.API_V1_STR)
app.include_router(farmers_router, prefix=settings.API_V1_STR)
app.include_router(claims_router, prefix=settings.API_V1_STR)
app.include_router(ivr_router, prefix=settings.API_V1_STR)
app.include_router(sms_router, prefix=settings.API_V1_STR)
app.include_router(officer_router, prefix=settings.API_V1_STR)
app.include_router(field_boundary_router, prefix=settings.API_V1_STR)
app.include_router(satellite_router, prefix=settings.API_V1_STR)
app.include_router(analysis_router, prefix=settings.API_V1_STR)
app.include_router(drone_router, prefix=settings.API_V1_STR)
app.include_router(policy_router, prefix=settings.API_V1_STR)
app.include_router(payout_router, prefix=settings.API_V1_STR)
app.include_router(report_router, prefix=settings.API_V1_STR)
app.include_router(payment_router, prefix=settings.API_V1_STR)

# Validation Error Handler
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = []
    for err in exc.errors():
        field = " -> ".join([str(loc) for loc in err.get("loc", [])])
        errors.append({"field": field, "message": err.get("msg")})
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"success": False, "error": "Validation Error", "details": errors}
    )

if __name__ == "__main__":
    import os, uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run("app.main:app", host="0.0.0.0", port=port, reload=False)
