from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship

from .db import Base


class JobStatus:
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    DONE = "DONE"
    FAILED = "FAILED"


class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    status = Column(String(20), default=JobStatus.PENDING, index=True)
    scenario_json = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    conjunctions = relationship("Conjunction", back_populates="job", cascade="all, delete-orphan")


class Conjunction(Base):
    __tablename__ = "conjunctions"

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=False, index=True)
    obj1 = Column(String(64), nullable=False)
    obj2 = Column(String(64), nullable=False)
    tca_seconds = Column(Float, nullable=False)  # time of closest approach (since scenario start)
    miss_distance_km = Column(Float, nullable=False)
    risk_score = Column(Float, nullable=False)
    risk_level = Column(String(16), nullable=False)

    job = relationship("Job", back_populates="conjunctions")


class Measurement(Base):
    __tablename__ = "measurements"

    id = Column(Integer, primary_key=True, index=True)
    source_id = Column(String(64), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    payload = Column(Text, nullable=False)
