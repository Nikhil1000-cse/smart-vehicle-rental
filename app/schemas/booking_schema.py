from pydantic import BaseModel
from datetime import date,datetime
from typing import Optional


class BookingCreate(BaseModel):
    vehicle_id: str
    start_date: date
    end_date: date
    coupon_code: str | None = None


class BookingResponse(BaseModel):
    id: str
    vehicle_id: str
    customer_id: str
    owner_id: str

    start_date: date
    end_date: date

    total_price: float

    coupon_code: str | None = None

    status: str
    payment_status: str | None = None

    refund_amount: float = 0
    refund_status: str | None = None

    cancellation_reason: str | None = None
    cancelled_by: str | None = None

    cancelled_at: datetime | None = None
    created_at: datetime

    class Config:
        from_attributes = True

class BookingUpdate(BaseModel):
    status: str = "Cancelled"
    cancellation_reason: str | None = None