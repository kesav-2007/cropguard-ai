import sqlalchemy as sa
from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import sessionmaker, declarative_base
from app.config import settings

db_url = settings.DATABASE_URL

connect_args = {}
if db_url.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

try:
    engine = create_engine(db_url, connect_args=connect_args)
    with engine.connect() as conn:
        pass
except Exception as e:
    print(f"Warning: Failed to connect to primary database ({db_url}): {e}")
    print("Falling back to local SQLite database: crop_insurance.db")
    db_url = "sqlite:///./crop_insurance.db"
    engine = create_engine(db_url, connect_args={"check_same_thread": False})

def ensure_schema_up_to_date(target_engine):
    try:
        inspector = inspect(target_engine)
        tables = inspector.get_table_names()
        if "drone_images" in tables:
            columns = [c["name"] for c in inspector.get_columns("drone_images")]
            with target_engine.begin() as conn:
                if "drone_id" not in columns:
                    conn.execute(sa.text("ALTER TABLE drone_images ADD COLUMN drone_id VARCHAR(50)"))
                if "quality_score" not in columns:
                    conn.execute(sa.text("ALTER TABLE drone_images ADD COLUMN quality_score FLOAT"))
                if "quality_label" not in columns:
                    conn.execute(sa.text("ALTER TABLE drone_images ADD COLUMN quality_label VARCHAR(50)"))
                if "affected_percentage" not in columns:
                    conn.execute(sa.text("ALTER TABLE drone_images ADD COLUMN affected_percentage FLOAT"))
                if "vegetation_indicator" not in columns:
                    conn.execute(sa.text("ALTER TABLE drone_images ADD COLUMN vegetation_indicator FLOAT"))
    except Exception as exc:
        print(f"Schema update notice: {exc}")

ensure_schema_up_to_date(engine)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
