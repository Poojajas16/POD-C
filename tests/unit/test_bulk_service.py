# tests/unit/test_bulk_service.py
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base
from app.services.bulk_service import BulkService
from app.models import BulkJob, BulkMessage


# ---- Setup in-memory database for unit tests ----
@pytest.fixture(scope="function")
def db_session():
    # ✅ Use future=True for SQLAlchemy 2.0 style
    engine = create_engine("sqlite:///:memory:", echo=False, future=True)
    TestingSessionLocal = sessionmaker(bind=engine, future=True)
    Base.metadata.create_all(bind=engine)

    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


# ---- Tests ----
def test_create_job_adds_messages(db_session):
    svc = BulkService(db_session)

    job = svc.create_job("hello_world", ["+91123", "+91456"])

    # ✅ Job should exist
    assert job.id is not None
    assert job.template == "hello_world"
    assert job.status == "queued"

    # ✅ Messages should be created
    messages = db_session.query(BulkMessage).all()
    assert len(messages) == 2
    assert all(m.job_id == job.id for m in messages)


def test_run_job_updates_status(db_session, monkeypatch):
    svc = BulkService(db_session)

    # Create a job with 1 number
    job = svc.create_job("hello_world", ["+91123"])

    # Monkeypatch _send_one to simulate success
    monkeypatch.setattr(svc, "_send_one", lambda to, tpl: True)

    svc.run_job(job.id)

    # ✅ Use SQLAlchemy 2.0 `.get()`
    updated_job = db_session.get(BulkJob, job.id)
    updated_msg = db_session.query(BulkMessage).first()

    # ✅ Job status should be "done"
    assert updated_job.status == "done"

    # ✅ Message status should be "sent"
    assert updated_msg.status == "sent"
