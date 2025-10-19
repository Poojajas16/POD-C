from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
import os

# ---------------------------
# Database URL (used by Docker & local)
# ---------------------------
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://devuser:devpass@db:5432/podc_dev")

# ---------------------------
# SQLAlchemy Setup
# ---------------------------
Base = declarative_base()  # ✅ define Base first

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# ✅ Import models AFTER Base is defined
# This ensures the models register themselves to this Base
from app import models

# ---------------------------
# FastAPI Dependency
# ---------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()



