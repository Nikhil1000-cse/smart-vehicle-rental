from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class DocumentResponse(BaseModel):
    id: str
    user_id: str

    aadhaar_image: Optional[str] = None
    driving_license_image: Optional[str] = None

    status: str

    verified_by: Optional[str] = None
    verified_at: Optional[datetime] = None

    created_at: datetime

    class Config:
        from_attributes = True