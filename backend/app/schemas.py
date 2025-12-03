from datetime import datetime
from typing import Any, List, Optional, Dict

from pydantic import BaseModel


class ScenarioModel(BaseModel):
    duration_hours: float
    step_seconds: float
    miss_distance_km: float
    objects: List[Dict[str, Any]]


class JobCreate(BaseModel):
    name: str
    scenario: ScenarioModel


class JobRead(BaseModel):
    id: int
    name: str
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class ConjunctionRead(BaseModel):
    id: int
    obj1: str
    obj2: str
    tca_seconds: float
    miss_distance_km: float
    risk_score: float
    risk_level: str

    class Config:
        orm_mode = True


class MeasurementIn(BaseModel):
    source_id: str
    payload: Dict[str, Any]
    timestamp: Optional[datetime] = None


class MeasurementRead(BaseModel):
    id: int
    source_id: str
    timestamp: datetime
    payload: Dict[str, Any]

    class Config:
        orm_mode = True
