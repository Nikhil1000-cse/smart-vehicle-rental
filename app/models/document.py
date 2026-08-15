from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class Document(BaseModel):
    id: Optional[str] = None
    user_id: str

    aadhaar_image: Optional[str] = None
    driving_license_image: Optional[str] = None

    status: str = "pending"

    verified_by: Optional[str] = None
    verified_at: Optional[datetime] = None

    owner_verified: bool = False
    owner_verified_by: str | None = None
    owner_verified_at: datetime | None = None

    created_at: datetime = datetime.utcnow()