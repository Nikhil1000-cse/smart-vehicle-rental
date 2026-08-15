from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class NotificationCreate(BaseModel):
    user_id: str
    title: str
    message: str
    type: str
    is_read: bool = False


class NotificationResponse(BaseModel):
    id: str = Field(alias="_id")
    user_id: str
    title: str
    message: str
    type: str
    is_read: bool
    created_at: datetime

    class Config:
        populate_by_name = True


class NotificationUpdate(BaseModel):
    is_read: Optional[bool] = None