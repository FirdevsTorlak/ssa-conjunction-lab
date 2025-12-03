import time
import traceback

from sqlalchemy.orm import Session

from app.db import SessionLocal, engine, Base
from app.models import Job, JobStatus, Conjunction
from app.ssa import run_conjunction_analysis


def process_pending_job(db: Session) -> bool:
    job = (
        db.query(Job)
        .filter(Job.status == JobStatus.PENDING)
        .order_by(Job.created_at.asc())
        .first()
    )
    if not job:
        return False

    print(f"[worker] Found pending job {job.id} ({job.name}), starting analysis.")
    job.status = JobStatus.RUNNING
    db.commit()
    db.refresh(job)

    try:
        results = run_conjunction_analysis(job.scenario_json)
        # Clear previous results for this job just in case
        db.query(Conjunction).filter(Conjunction.job_id == job.id).delete()
        db.commit()

        for ev in results:
            row = Conjunction(
                job_id=job.id,
                obj1=ev["obj1"],
                obj2=ev["obj2"],
                tca_seconds=ev["tca_seconds"],
                miss_distance_km=ev["miss_distance_km"],
                risk_score=ev["risk_score"],
                risk_level=ev["risk_level"],
            )
            db.add(row)

        job.status = JobStatus.DONE
        db.commit()
        print(f"[worker] Job {job.id} completed with {len(results)} conjunction(s).")
    except Exception as exc:  # noqa: BLE001
        print(f"[worker] Error while processing job {job.id}: {exc}")
        traceback.print_exc()
        job.status = JobStatus.FAILED
        db.commit()

    return True


def main_loop():
    print("[worker] Starting SSA conjunction worker loop.")
    # Ensure tables exist
    Base.metadata.create_all(bind=engine)

    while True:
        db = SessionLocal()
        try:
            processed = process_pending_job(db)
        finally:
            db.close()

        if not processed:
            time.sleep(5.0)


if __name__ == "__main__":
    main_loop()
