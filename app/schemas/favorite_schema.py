from datetime import datetime

from pydantic import BaseModel


class FavoriteResponse(BaseModel):
    id: str
    customer_id: str
    vehicle_id: str
    created_at: datetime