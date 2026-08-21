# AI-Based Crop Insurance Claim Verification Using Satellite & Drone Imagery

### Inclusive Crop Insurance Verification Platform for Andhra Pradesh Farmers (Phases 1–7 Monorepo)

---

## 🌾 Project Overview

This project provides an inclusive, multi-channel crop insurance claim verification system for Andhra Pradesh farmers. It bridges the digital divide by supporting two primary farmer access channels connected to a unified backend engine:

1. **Smartphone Users**: Access via a responsive React web application to register profiles, file loss claims with interactive GeoJSON polygon GIS map pickers, view verification progress timelines, inspect satellite/drone/AI evidence reports, download official A4 PDF claim reports, and view direct-benefit mock payment status.
2. **Keypad / Feature-Phone Users**: Access via simulated IVR (Interactive Voice Response) and SMS. Requires **no internet**, **no Android/iOS app**, and operates entirely through standard keypad inputs in English, Telugu, or Hindi.

All claims flow into a unified **FastAPI + PostgreSQL** backend database, secured by **JWT-Based Authentication**, **Refresh Token Rotation**, **Rate Limiting**, **Security Headers**, **Magic Byte Upload Validation**, and **Role-Based Access Control (RBAC)** for Farmers, District Agricultural Officers, and System Administrators.

---

## 📌 Problem Statement

Farmers in Andhra Pradesh often face delayed crop insurance payouts due to manual field verification backlogs, lack of accessible filing channels for non-smartphone owners, and fragmented loss reporting.

---

## 💡 Solution Architecture

```
SMARTPHONE FARMER                                KEYPAD PHONE FARMER
       │                                                 │
       │ Responsive Web App (JWT Auth)                   │ IVR Keypad / SMS
       ▼                                                 ▼
┌────────────────────────────────────────────────────────────────────────┐
│             FASTAPI BACKEND (Python / PostgreSQL / Docker)             │
│   • JWT Auth & Refresh Tokens    • Security Headers (nosniff/DENY)     │
│   • Role-Based Access Control    • Endpoint Rate Limiting              │
│   • Magic Byte File Hardening    • Metadata Audit Redaction            │
└────────────────────────────────────────────────────────────────────────┘
       │                                                 │
       ▼                                                 ▼
┌──────────────────────────────┐        ┌────────────────────────────────┐
│   FIELD BOUNDARY GIS MAP     │        │ COPERNICUS DATA SPACE ENGINE   │
│   (GeoJSON Polygon / Acres)  │        │ (Sentinel-1 SAR / Sentinel-2)  │
└──────────────────────────────┘        └────────────────────────────────┘
       │                                                 │
       └───────────────────────┬─────────────────────────┘
                               │
                               ▼
            ┌────────────────────────────────────┐
            │ GEOSPATIAL RASTER & DRONE ENGINE   │
            │ • Sentinel-2 BOA Reflectance NDVI  │
            │ • Sentinel-1 SAR Flood Extents     │
            │ • UAV Drone High-Res RGB (ExG/VGI) │
            └────────────────────────────────────┘
                               │
                               ▼
            ┌────────────────────────────────────┐
            │ GOOGLE GEMINI AI INTERPRETATION    │
            │ ("AI-Assisted Evidence Only" —     │
            │   Cannot approve or set payouts)   │
            └────────────────────────────────────┘
                               │
                               ▼
            ┌────────────────────────────────────┐
            │ HUMAN OFFICER FIELD VERIFICATION   │
            │ & DETERMINISTIC PAYOUT ENGINE      │
            │ (Human Officer retains 100% final  │
            │  approval & payout decision)       │
            └────────────────────────────────────┘
                               │
                               ▼
            ┌────────────────────────────────────┐
            │ DIRECT BENEFIT TRANSFER GATEWAY    │
            │ (Phase 7 Abstract Provider Gateway │
            │  with Mock active provider & stub) │
            └────────────────────────────────────┘
```

---

## 🛡️ Phase 7: Production Hardening, Database Migrations & Deployment

Phase 7 hardens the platform for production deployment with relational database migrations, containerized orchestration, strict upload verification, audit logging redaction, rate limiting, and container readiness probes.

### 1. Alembic PostgreSQL Migrations
- **Alembic Engine**: Complete revision history setup in `alembic.ini` and `alembic/env.py`.
- **Initial Migration**: `001_initial_migration.py` covers all 15 system models (`User`, `Farmer`, `Claim`, `FieldBoundary`, `Sentinel2Data`, `Sentinel1Data`, `RasterAnalysis`, `DroneVerification`, `DroneImage`, `DroneAnalysis`, `AIAssessment`, `PayoutPolicy`, `PayoutCalculation`, `ClaimPayment`, `ClaimAuditEvent`, `AuditLog`).

### 2. Multi-Stage Docker & Compose Support
- **Backend Dockerfile**: Fast multi-stage Python 3.11 container running Uvicorn.
- **Frontend Dockerfile**: Multi-stage Vite build served via Nginx reverse proxy with gzip and security headers.
- **docker-compose.yml**: Orchestrates PostgreSQL 15, FastAPI backend, and React Nginx frontend in an isolated bridge network.

### 3. File Upload Security Hardening
- **Magic Byte Validation**: Direct inspection of file headers (`PNG` `\x89PNG\r\n\x1a\n`, `JPEG` `\xff\xd8\xff`, `GeoTIFF` `II*\x00`/`MM\x00*`).
- **Double Extension Rejection**: Blocks malicious filenames like `photo.jpg.exe` or `data.py.png`.
- **MIME & Size Limits**: Strict content-type validation and max size enforcement (default 50MB).
- **Path Traversal Protection**: File basenames assigned via UUID preventing directory traversal.

### 4. Enterprise Security Middleware & Redaction
- **API Security Headers**: `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `X-XSS-Protection`, `Strict-Transport-Security`, `X-Request-ID` tracing.
- **Production Error Sanitization**: Returns sanitized HTTP 500 responses without exposing internal Python stack traces when `APP_ENV=production`.
- **Audit Metadata Redaction**: Sanitizes audit event payloads to prevent passwords, tokens, API keys, or payment credentials from entering logs.

### 5. Health & Readiness Probes
- `/api/health`: Liveness probe returning service status.
- `/api/readiness`: Production readiness probe validating database connectivity (`SELECT 1`), config parameters, and storage directory write permissions.

---

## 🔒 Security & Access Matrix

| Capability / API Endpoint | FARMER | OFFICER | ADMIN |
|---|:---:|:---:|:---:|
| View Own Profile & Claims (`/api/auth/me`, `/api/farmer/claims/...`) | ✅ (Own Only) | ✅ | ✅ |
| Refresh JWT Token (`POST /api/auth/refresh`) | ✅ | ✅ | ✅ |
| Submit New Claim (`POST /api/claims`) | ✅ (Own Only) | ✅ | ✅ |
| Download Own PDF Report & Payment Receipt | ✅ (Own Only) | ✅ | ✅ |
| Access Other Farmer's Data / Claims / PDF | ❌ (403 Forbidden) | ✅ | ✅ |
| Record Officer Verification (`POST /api/claims/.../verification`) | ❌ (403 Forbidden) | ✅ | ✅ |
| Calculate & Approve Payout (`POST /api/claims/.../payout/approve`) | ❌ (403 Forbidden) | ✅ | ✅ |
| Initiate Payment (`POST /api/claims/.../payment/initiate`) | ❌ (403 Forbidden) | ✅ | ✅ |
| Process Payment (`POST /api/claims/.../payment/process`) | ❌ (403 Forbidden) | ❌ | ✅ |
| Cancel Payment (`POST /api/claims/.../payment/cancel`) | ❌ (403 Forbidden) | ❌ | ✅ |
| System Governance & Health (`/api/admin/...`, `/api/readiness`) | ❌ (403 Forbidden) | ❌ | ✅ |

---

## 🛠️ Technology Stack

### Backend
- **Python 3.11+**
- **FastAPI**: Asynchronous Python API framework
- **Alembic**: Database migrations management
- **PyJWT & Bcrypt**: JWT authentication, refresh token rotation, and bcrypt password hashing
- **SQLAlchemy 2.0 & Psycopg3**: ORM for relational database management
- **PostgreSQL**: Production relational database (with automatic SQLite in-memory fallback for pytest)
- **ReportLab**: Professional A4 PDF report & receipt generation
- **Rasterio & NumPy**: Geospatial raster array calculations and spectral index processing
- **Pydantic v2**: Data validation and settings management
- **Pytest & HTTPX**: Comprehensive automated test suite (118 test cases)

### Frontend
- **React 18 & Vite 5**: Responsive web application
- **AuthContext**: Global JWT authentication & user state management
- **Tailwind CSS**: Agriculture-themed styling
- **Leaflet & React-Leaflet**: Interactive GIS field polygon map picker
- **Axios**: Interceptor-enabled API HTTP client
- **Docker & Nginx**: Production web container and reverse proxy

---

## ⚠️ Human Authority & AI Guardrail Rule

> [!IMPORTANT]
> **Gemini AI Assessment Guardrail**: Google Gemini provides explainable evidence summaries **only**. Gemini can **never** approve/reject claims, set verified damage percentage, calculate final payouts, or initiate payments. The final claim decision, payout approval, and payment governance rest **100% with authorized human officers and administrators**.

---

## ⚙️ Production Environment Variables (`.env.example`)

```env
APP_ENV="production"
PROJECT_NAME="AI-Based Crop Insurance Claim Verification Platform"
VERSION="1.0.0"
API_V1_STR="/api"

# Database Configuration (PostgreSQL)
DATABASE_URL="postgresql://cropguard:CropGuard2026SecurePass@postgres:5432/cropguard_db"

# Security & Authentication
JWT_SECRET_KEY="replace_with_secure_production_64_character_hex_secret"
JWT_ALGORITHM="HS256"
ACCESS_TOKEN_EXPIRE_MINUTES=60
REFRESH_TOKEN_EXPIRE_DAYS=7

# Rate Limiting
RATE_LIMIT_LOGIN="5/minute"
RATE_LIMIT_UPLOAD="10/minute"
RATE_LIMIT_DEFAULT="100/minute"

# Payment Gateway Configuration
PAYMENT_MODE="mock"
MOCK_PAYMENT_SUCCESS=true

# Satellite & AI Settings
SATELLITE_MODE="demo"
DRONE_MODE="demo"
COPERNICUS_CLIENT_ID=""
COPERNICUS_CLIENT_SECRET=""
GEMINI_API_KEY=""
GEMINI_MODEL="gemini-1.5-flash"

# CORS Allowed Origins
CORS_ORIGINS="http://localhost:3000,http://localhost:80"
```

---

## 🚀 Deployment & Test Commands

### 1. Run Docker Compose (Production Setup)
```bash
docker-compose up --build -d
```

### 2. Run Database Migrations (Alembic)
```bash
cd crop-insurance-ai/backend
alembic upgrade head
```

### 3. Run Complete Automated Pytest Suite (118 Test Cases)
```bash
cd crop-insurance-ai/backend
python -m pytest -v
```

---

## 📑 End-to-End Acceptance Scenario (Farmer Registration to Payment Disbursement)

1. **Farmer Registration**: Farmer registers or logs in via `/api/auth/register` or `/login`.
2. **Claim Filing**: Farmer submits loss claim `CLM-2026-000001` (4.5 Acres, Paddy, Flood).
3. **Officer Review & Evidence**: Officer logs in, inspects Sentinel-1/2 satellite imagery and UAV drone analysis.
4. **Officer Verification**: Officer records verified affected area (3.2 Acres) and damage percentage (65%).
5. **Payout Calculation**: Deterministic payout engine calculates **₹73,125 INR**.
6. **Officer Approval**: Officer approves payout $\rightarrow$ Status transitions to `OFFICER_APPROVED`.
7. **Mock Payment Initiation**: Officer/Admin initiates payment $\rightarrow$ `PAYMENT_PENDING` $\rightarrow$ `PAYMENT_INITIATED`.
8. **Mock Payment Processing**: Abstract payment engine executes transaction $\rightarrow$ `PAYMENT_PROCESSED` with transaction reference `SIM-TXN-2026-XXXXXX`.
9. **Farmer Dashboard**: Farmer logs in and sees `APPROVED`, `₹73,125 INR`, `PAYMENT_PROCESSED`, Transaction ID, and downloads PDF receipt.
10. **Audit Log & Multi-Channel Notifications**: Complete audit trail recorded, IVR speaks payment completion status, and automated SMS receipt dispatched.
