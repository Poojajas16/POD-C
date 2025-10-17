import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models import Base
from app.main import app  # assumes your FastAPI entry is in app/main.py
from app.database import get_db

# ----------------------
# Setup test DB
# ----------------------
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)

# Dependency override for testing
def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


# ----------------------
# Tests
# ----------------------
def test_incoming_message_flow():
    # Simulate incoming message
    payload = {"from_number": "1111", "text": "Hello, what is the price?"}
    response = client.post("/incoming", params=payload)

    assert response.status_code == 200
    data = response.json()
    assert "id" in data
    assert data["language"] == "en"
    assert data["intent"] in ["greeting", "pricing_query"]  # depends which keyword matched


def test_second_message_reuses_conversation():
    # Send first message
    client.post("/incoming", params={"from_number": "2222", "text": "Hi"})
    # Send second message within same window (30 mins)
    response = client.post("/incoming", params={"from_number": "2222", "text": "I want to buy"})
    data = response.json()

    assert data["intent"] == "purchase_intent"
