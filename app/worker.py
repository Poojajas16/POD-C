# app/worker.py
import time
from app.database import SessionLocal
from app.models import BulkJob
from app.services.bulk_service import BulkService


def worker_loop(poll: int = 5):
    """
    Background worker that continuously polls for queued jobs and processes them.
    :param poll: polling interval in seconds
    """
    print(f"[Worker] Starting worker loop. Polling every {poll} seconds...")
    while True:
        db = SessionLocal()
        try:
            # Look for the first queued job
            job = db.query(BulkJob).filter(BulkJob.status == "queued").first()
            if job:
                print(f"[Worker] Found job {job.id}, running...")
                BulkService(db).run_job(job.id)
                print(f"[Worker] Finished job {job.id}")
        except Exception as e:
            print(f"[Worker] Error: {e}")
        finally:
            db.close()

        # Sleep before polling again
        time.sleep(poll)


if __name__ == "__main__":
    worker_loop()

