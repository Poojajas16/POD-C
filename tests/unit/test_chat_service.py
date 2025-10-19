import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models import Base
from app.services.chat_service import ChatService

# ---------------------------
# Database Fixture
# ---------------------------
@pytest.fixture(scope="function")
def db_session():
    """
    Creates an in-memory SQLite database and session for testing.
    All tables are created fresh before each test and dropped afterward.
    """
    # Create an in-memory database
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    # Create all tables
    Base.metadata.create_all(bind=engine)

    # Create a new session
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        # Drop all tables and dispose engine after each test
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


# ---------------------------
# Unit Test for ChatService
# ---------------------------
def test_save_incoming_message(db_session):
    """
    Test that a new incoming message creates both a conversation and message entry.
    """
    service = ChatService(db_session)
    convo, msg = service.save_incoming_message("12345", "Hello there!")

    assert msg.text == "Hello there!"
    assert convo.customer_number == "12345"
    assert msg.id is not None
