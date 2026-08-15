from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class PaymentCreate(BaseModel):
    payment_method: Literal[
        "UPI",
        "Card",
        "Net Banking",
        "Cash"
    ]


class PaymentResponse(BaseModel):
    id: str

    booking_id: str

    customer_id: str

    amount: float

    transaction_id: str

    payment_method: str

    payment_status: str

    refund_status: str

    paid_at: datetime