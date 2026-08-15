from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class VehicleCreate(BaseModel):
    brand: str
    model: str
    year: int
    fuel_type: str
    transmission: str
    seating_capacity: int
    mileage: float
    rental_price: float
    location: str
    description: Optional[str] = None


class VehicleResponse(BaseModel):
    id: str
    owner_id: str
    brand: str
    model: str
    year: int
    fuel_type: str
    transmission: str
    seating_capacity: int
    mileage: float
    rental_price: float
    location: str
    description: str | None
    availability: bool
    images: list[str]
    created_at: datetime
    status : str = "Pending"

    average_rating: float
    total_reviews: int


class VehicleUpdate(BaseModel):
    brand: str | None = None
    model: str | None = None
    year: int | None = None
    fuel_type: str | None = None
    transmission: str | None = None
    seating_capacity: int | None = None
    mileage: float | None = None
    rental_price: float | None = None
    location: str | None = None
    description: str | None = None
    availability: bool | None = None