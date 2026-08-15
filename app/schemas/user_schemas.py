# A schema defines what data the API should accept from the client and what data it should return.

from pydantic import BaseModel, EmailStr, Field
from typing import Literal
from datetime import datetime

class UserCreate(BaseModel):
    full_name: str = Field(..., min_length=3, max_length=50)

    email: EmailStr

    phone: str = Field(..., min_length=10, max_length=10)

    city: str = Field(..., min_length=2, max_length=50)

    password: str = Field(..., min_length=8)

    role: Literal["customer", "owner"] = "customer"

class UserLogin(BaseModel):
    email: EmailStr
    password : str

class UserResponse(BaseModel):
    id: str
    full_name: str
    email: EmailStr
    phone: str
    role: str

    is_active: bool

    profile_image: str | None = None
    cover_image: str | None = None

    city: str | None = None
    about: str | None = None

    created_at: datetime


class Token(BaseModel):
    access_token: str
    token_type: str

class ForgotPassword(BaseModel):
    email: EmailStr


class ResetPassword(BaseModel):
    token: str

    new_password: str = Field(
        ...,
        min_length=8
    )