import json
from datetime import datetime
from typing import List

from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

from .db import Base, engine, SessionLocal
from .models import Job, JobStatus, Conjunction, Measurement
from .schemas import JobCreate, JobRead, ConjunctionRead, MeasurementIn, MeasurementRead
from .ssa import run_conjunction_analysis

app = FastAPI(
    title="SSA Conjunction Lab API",
    description="Small SSA / conjunction analysis backend for portfolio use.",
    version="0.1.0",
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.on_event("startup")
def startup_event():
    Base.metadata.create_all(bind=engine)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/jobs", response_model=JobRead)
def create_job(job_in: JobCreate, db: Session = Depends(get_db)):
    scenario_json = job_in.scenario.json()
    job = Job(
        name=job_in.name,
        status=JobStatus.PENDING,
        scenario_json=scenario_json,
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


@app.get("/jobs", response_model=List[JobRead])
def list_jobs(db: Session = Depends(get_db)):
    jobs = db.query(Job).order_by(Job.created_at.desc()).all()
    return jobs


@app.get("/jobs/{job_id}", response_model=JobRead)
def get_job(job_id: int, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@app.get("/jobs/{job_id}/conjunctions", response_model=List[ConjunctionRead])
def get_job_conjunctions(job_id: int, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    rows = (
        db.query(Conjunction)
        .filter(Conjunction.job_id == job_id)
        .order_by(Conjunction.miss_distance_km.asc())
        .all()
    )
    return rows


@app.post("/measurements", response_model=MeasurementRead)
def ingest_measurement(meas: MeasurementIn, db: Session = Depends(get_db)):
    ts = meas.timestamp or datetime.utcnow()
    payload_str = json.dumps(meas.payload)
    row = Measurement(
        source_id=meas.source_id,
        timestamp=ts,
        payload=payload_str,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    # Convert payload back to dict for API response
    return MeasurementRead(
        id=row.id,
        source_id=row.source_id,
        timestamp=row.timestamp,
        payload=meas.payload,
    )
