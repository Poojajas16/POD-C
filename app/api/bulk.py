# app/api/bulk.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.services.bulk_service import BulkService
from app.models import BulkJob, BulkMessage

router = APIRouter(prefix="/bulk", tags=["Bulk Messaging"])

# Dependency: get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ----------------------------
# Create a new bulk job
# ----------------------------
@router.post("/jobs")
def create_job(template: str, numbers: list[str], db: Session = Depends(get_db)):
    job = BulkService(db).create_job(template, numbers)
    return {
        "job_id": job.id,
        "template": job.template,
        "status": job.status,
        "numbers": numbers,
    }


# ----------------------------
# Get job status
# ----------------------------
@router.get("/jobs/{job_id}")
def job_status(job_id: int, db: Session = Depends(get_db)):
    job = db.get(BulkJob, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    messages = db.query(BulkMessage).filter_by(job_id=job_id).all()
    return {
        "job_id": job.id,
        "status": job.status,
        "messages": [
            {"id": m.id, "to": m.to_number, "status": m.status}
            for m in messages
        ],
    }
