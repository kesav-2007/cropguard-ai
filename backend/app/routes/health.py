import os
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.database import get_db
from app.config import settings

router = APIRouter(tags=["Health & Readiness"])

@router.get("/health", status_code=status.HTTP_200_OK)
def get_health_status():
    is_cfg = bool(settings.GEMINI_API_KEY and not settings.GEMINI_API_KEY.startswith("your_"))
    return {
        "status": "ok",
        "service": "crop-insurance-backend",
        "version": settings.VERSION,
        "gemini_configured": is_cfg
    }

@router.get("/health/gemini", status_code=status.HTTP_200_OK)
def get_gemini_health_status():
    from app.services.ai.gemini_provider import GeminiProvider
    provider = GeminiProvider()
    return provider.test_connection()

@router.get("/seed", status_code=status.HTTP_200_OK)
def trigger_database_seed():
    from seed_data import seed_database
    try:
        seed_database()
        return {"status": "success", "message": "Database seeded with sample claims."}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@router.get("/readiness", status_code=status.HTTP_200_OK)
def get_readiness_status(db: Session = Depends(get_db)):
    readiness_checks = {
        "database": False,
        "configuration": False,
        "storage": False
    }

    # 1. Check Database Connectivity
    try:
        db.execute(text("SELECT 1"))
        readiness_checks["database"] = True
    except Exception as e:
        readiness_checks["database"] = False

    # 2. Check Required Configuration
    if settings.PROJECT_NAME and settings.DATABASE_URL:
        readiness_checks["configuration"] = True

    # 3. Check Storage Directory Writability
    upload_dir = settings.DRONE_UPLOAD_DIR
    try:
        os.makedirs(upload_dir, exist_ok=True)
        readiness_checks["storage"] = True
    except Exception:
        readiness_checks["storage"] = False

    is_ready = all(readiness_checks.values())

    if not is_ready:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "status": "not_ready",
                "checks": readiness_checks
            }
        )

    return {
        "status": "ready",
        "checks": readiness_checks,
        "environment": settings.APP_ENV
    }
