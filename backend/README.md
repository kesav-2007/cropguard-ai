# Crop Insurance Backend API

FastAPI backend service for AI-Based Crop Insurance Claim Verification System for Andhra Pradesh Farmers.

## Tech Stack
- **Python 3.11+**
- **FastAPI & Uvicorn**
- **SQLAlchemy & PostgreSQL** (with automatic SQLite fallback for local dev)
- **Pydantic v2**

## Running the Backend

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Seed demo database:
   ```bash
   python seed_data.py
   ```

3. Start server:
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```

4. Swagger UI Documentation:
   Navigate to [http://localhost:8000/api/docs](http://localhost:8000/api/docs)

## Running Automated Tests

```bash
pytest -v
```
