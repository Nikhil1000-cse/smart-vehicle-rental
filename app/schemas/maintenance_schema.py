from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, Field


class MaintenanceCreate(BaseModel):
    vehicle_id: str
    title: str = Field(..., min_length=3, max_length=100)
    description: str
    maintenance_date: date
    estimated_cost: float = Field(..., ge=0)


class MaintenanceUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    maintenance_date: Optional[date] = None
    estimated_cost: Optional[float] = Field(None, ge=0)
    completed: Optional[bool] = None


class MaintenanceResponse(BaseModel):
    id: str
    vehicle_id: str
    owner_id: str

    title: str
    description: str

    maintenance_date: date
    estimated_cost: float

    completed: bool

    created_at: datetime