import os
from typing import List, Union
from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV_PATH = os.path.join(BASE_DIR, ".env")
if os.path.exists(ENV_PATH):
    load_dotenv(ENV_PATH, override=True)

class Settings(BaseSettings):
    APP_ENV: str = os.getenv("APP_ENV", "development").lower()
    PROJECT_NAME: str = "AI-Based Crop Insurance Claim Verification"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api"
    
    RAW_DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./crop_insurance.db")

    @property
    def DATABASE_URL(self) -> str:
        url = self.RAW_DATABASE_URL
        if url and url.startswith("postgres://"):
            return url.replace("postgres://", "postgresql://", 1)
        return url

    FRONTEND_URL: str = os.getenv("FRONTEND_URL", "https://frontend-snowy-six-42.vercel.app")
    
    CORS_ORIGINS_RAW: str = os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,http://localhost:3000,http://127.0.0.1:5173,http://127.0.0.1:3000,https://frontend-snowy-six-42.vercel.app,https://frontend-fud9zve71-madhupeddinti539-4736s-projects.vercel.app"
    )

    @property
    def cors_origins_list(self) -> List[str]:
        origins = []
        if isinstance(self.CORS_ORIGINS_RAW, list):
            origins = list(self.CORS_ORIGINS_RAW)
        else:
            origins = [o.strip() for o in self.CORS_ORIGINS_RAW.split(",") if o.strip()]
        
        if self.FRONTEND_URL and self.FRONTEND_URL.strip():
            clean_fe = self.FRONTEND_URL.strip()
            if clean_fe not in origins:
                origins.append(clean_fe)
        return origins

    # Phase 2 & 3.5 Copernicus Data Space & Gemini Settings
    SATELLITE_MODE: str = os.getenv("SATELLITE_MODE", "live").lower()  # 'live' or 'demo'
    COPERNICUS_CLIENT_ID: str = os.getenv("COPERNICUS_CLIENT_ID", "")
    COPERNICUS_CLIENT_SECRET: str = os.getenv("COPERNICUS_CLIENT_SECRET", "")
    COPERNICUS_TOKEN_URL: str = os.getenv(
        "COPERNICUS_TOKEN_URL",
        "https://identity.dataspace.copernicus.eu/auth/realms/CDSE/protocol/openid-connect/token"
    )
    COPERNICUS_CATALOG_URL: str = os.getenv(
        "COPERNICUS_CATALOG_URL",
        "https://catalogue.dataspace.copernicus.eu/odata/v1/Products"
    )
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-3.5-flash")

    # Phase 3.5 Sentinel-1 SAR Threshold Settings (dB)
    S1_CHANGE_THRESHOLD_DB: float = float(os.getenv("S1_CHANGE_THRESHOLD_DB", "-3.0"))
    S1_ABSOLUTE_THRESHOLD_DB: float = float(os.getenv("S1_ABSOLUTE_THRESHOLD_DB", "-15.0"))

    # Phase 4 Drone Pipeline Settings
    DRONE_MODE: str = os.getenv("DRONE_MODE", "live").lower()  # 'live' or 'demo'
    DRONE_MAX_UPLOAD_MB: int = int(os.getenv("DRONE_MAX_UPLOAD_MB", "200"))
    DRONE_UPLOAD_DIR: str = os.getenv("DRONE_UPLOAD_DIR", "uploads/drone")

    # Phase 6 & 7 Authentication & JWT Settings
    JWT_SECRET_KEY: str = os.getenv("JWT_SECRET_KEY", os.getenv("JWT_SECRET", "cropguard_ai_ap_farmer_secure_jwt_secret_key_2026"))
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
    REFRESH_TOKEN_EXPIRE_DAYS: int = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))

    @property
    def JWT_SECRET(self) -> str:
        return self.JWT_SECRET_KEY

    # Phase 6 & 7 Payment Simulation & Provider Settings
    PAYMENT_SIMULATION_MODE: str = os.getenv("PAYMENT_SIMULATION_MODE", "success").lower()
    PAYMENT_MODE: str = os.getenv("PAYMENT_MODE", "mock").lower()
    MOCK_PAYMENT_SUCCESS: bool = os.getenv("MOCK_PAYMENT_SUCCESS", "true").lower() in ("true", "1", "yes")

    # Phase 7 Rate Limiting Settings
    RATE_LIMIT_ENABLED: bool = os.getenv("RATE_LIMIT_ENABLED", "true").lower() in ("true", "1", "yes")
    RATE_LIMIT_LOGIN: str = os.getenv("RATE_LIMIT_LOGIN", "5/minute")
    RATE_LIMIT_GENERAL: str = os.getenv("RATE_LIMIT_GENERAL", "100/minute")
    RATE_LIMIT_UPLOAD: str = os.getenv("RATE_LIMIT_UPLOAD", "10/hour")

    # Phase 8 IVR Voice Call & Twilio Settings
    TWILIO_ACCOUNT_SID: str = os.getenv("TWILIO_ACCOUNT_SID", "")
    TWILIO_AUTH_TOKEN: str = os.getenv("TWILIO_AUTH_TOKEN", "")
    TWILIO_PHONE_NUMBER: str = os.getenv("TWILIO_PHONE_NUMBER", "")
    BACKEND_PUBLIC_URL: str = os.getenv("BACKEND_PUBLIC_URL", os.getenv("RENDER_EXTERNAL_URL", ""))

    @property
    def twilio_configured(self) -> bool:
        return bool(self.TWILIO_ACCOUNT_SID.strip() and self.TWILIO_AUTH_TOKEN.strip() and self.TWILIO_PHONE_NUMBER.strip())

    model_config = SettingsConfigDict(
        env_file=ENV_PATH,
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()
