import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base, get_db  # Base from app/database.py
from app.main import app
from app import models  # ✅ ensures Conversation & Message are registered

# ----------------------
# ✅ Setup test DB (in-memory)
# ----------------------
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# ✅ Create all tables now that models are imported
Base.metadata.create_all(bind=engine)

# ----------------------
# ✅ Dependency override
# ----------------------
def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

# Inject test DB
app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


