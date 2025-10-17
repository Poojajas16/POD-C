import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models import Base
from app.services.chat_service import ChatService

@pytest.fixture(scope="function")
def db_session():
    engine = create_engine("sqlite:///:memory:")
    TestingSessionLocal = sessionmaker(bind=engine)
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()

def test_save_incoming_message(db_session):
    service = ChatService(db_session)

    msg = service.save_incoming("12345", "Hello, how much is this?")
    assert msg.language == "en"
    assert msg.intent in ["greeting", "pricing_query"]
