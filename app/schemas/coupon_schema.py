from datetime import datetime
from pydantic import BaseModel, Field
from typing import Literal


class CouponCreate(BaseModel):
    code: str
    discount_type: Literal["percentage", "fixed"]
    discount_value: float = Field(gt=0)
    max_discount: float = Field(gt=0)
    minimum_booking_amount: float = Field(ge=0)
    expiry_date: datetime
    usage_limit: int = Field(gt=0)


class CouponResponse(BaseModel):
    id: str
    code: str
    discount_type: str
    discount_value: float
    max_discount: float
    minimum_booking_amount: float
    expiry_date: datetime
    usage_limit: int
    used_count: int
    is_active: bool
    created_at: datetime