from datetime import datetime

from pydantic import BaseModel, Field


class ReviewCreate(BaseModel):
    booking_id: str
    vehicle_id: str
    rating: int = Field(..., ge=1, le=5)
    review: str


class ReviewUpdate(BaseModel):
    rating: int = Field(..., ge=1, le=5)
    review: str


class ReviewResponse(BaseModel):
    id: str
    booking_id: str
    vehicle_id: str
    customer_id: str
    rating: int
    review: str
    created_at: datetime


class VehicleReviewResponse(BaseModel):
    average_rating: float
    total_reviews: int
    reviews: list[ReviewResponse]