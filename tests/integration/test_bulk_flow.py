# tests/integration/test_bulk_flow.py
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base
from app.services.bulk_service import BulkService
from app.models import BulkJob, BulkMessage


# ---- Setup Test Database (SQLite in-memory) ----
@pytest.fixture(scope="function")
def db_session():
    engine = create_engine("sqlite:///:memory:", echo=False, future=True)
    TestingSessionLocal = sessionmaker(bind=engine, future=True)
    Base.metadata.create_all(bind=engine)

    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


# ---- Integration Test ----
def test_run_job_marks_sent(mocker, db_session):
    """
    End-to-end test:
    - Create a job with one number
    - Mock WhatsApp send_template
    - Run the job
    - Verify message status is 'sent'
    """

    # ✅ Mock the WhatsApp client call
    mocker.patch(
        "app.services.bulk_service.send_template",
        return_value={"messages": [{"id": "ok"}]},
    )

    svc = BulkService(db_session)

    # ✅ Create job
    job = svc.create_job("hello_world", ["+91123"])

    # ✅ Run job (batch_size=1 to process one message at a time)
    svc.run_job(job.id, batch_size=1)

    # ✅ Verify DB state (using SQLAlchemy 2.0 style .get())
    job_in_db = db_session.get(BulkJob, job.id)
    msgs = db_session.query(BulkMessage).all()

    assert job_in_db.status == "done"
    assert len(msgs) == 1
    assert msgs[0].status == "sent"

