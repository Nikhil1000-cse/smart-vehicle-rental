from app.database.mongodb import db
from app.models.user_model import (create_user_document, serialize_user )
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token
)
from bson import ObjectId
import secrets
from datetime import datetime, timedelta, timezone
from fastapi import UploadFile
import os
import shutil
from uuid import uuid4



PROFILE_UPLOAD_DIR = "uploads/profile"

os.makedirs(PROFILE_UPLOAD_DIR, exist_ok=True)


user_collection = db.users

async def get_user_by_email(email:str):
    return await user_collection.find_one(
        {"email": email}
    )

async def register_user(user):
    existing_user = await get_user_by_email(
        user.email
    )

    if existing_user:
        return None
    
    hashed_password = hash_password(
        user.password
    )

    user_dict = user.model_dump()

    user_dict["password"] = hashed_password

    document = create_user_document(
        user_dict
    )

    result = await user_collection.insert_one(
        document
    )

    document["id"] = str(result.inserted_id)

    document.pop("password")

    return document


async def login_user(form_data):

    existing_user = await get_user_by_email(form_data.username)

    if not existing_user:
        return None

    if not verify_password(
        form_data.password,
        existing_user["password"]
    ):
        return None

    access_token = create_access_token(
    {
        "sub": str(existing_user["_id"]),
        "email": existing_user["email"],
        "role": existing_user["role"]
    }
)

    print("=" * 60)
    print("NEW TOKEN CREATED:")
    print(access_token)
    print("=" * 60)

    return {
        "access_token": access_token,
        "token_type": "bearer"
}

async def get_current_user_service(user_id:str):
    user = await user_collection.find_one(
        {
            "_id": ObjectId(user_id)
        }
    )

    if not user:
        return None
    
    user["id"] = str(user["_id"])

    user.pop("_id")
    user.pop("password")

    return user

async def forgot_password(email: str):
    return "Email service disabled"

def serialize_user(user):

    return {

        "id": str(user["_id"]),

        "full_name": user.get("full_name"),

        "email": user.get("email"),

        "phone": user.get("phone"),

        "role": user.get("role"),

        "city": user.get("city", ""),

        "about": user.get("about", ""),

        "profile_image": user.get(
            "profile_image",
            ""
        ),

        "cover_image": user.get(
            "cover_image",
            ""
        ),

        "rating": user.get(
            "rating",
            4.8
        ),

        "total_reviews": user.get(
            "total_reviews",
            0
        ),

        "is_active": user.get("is_active"),

        "created_at": user.get("created_at")

    }

async def update_owner_profile(
    user_id: str,
    full_name: str,
    phone: str,
    profile_image: UploadFile | None,
    cover_image: UploadFile | None,
    city: str,
    about: str,
):
    """
    Update owner profile.

    Editable fields:
    - Full Name
    - Phone
    - City
    - About / Description
    - Profile Photo
    - Cover Photo
    """

    # ==========================================================
    # VALIDATE BASIC DATA
    # ==========================================================

    full_name = (full_name or "").strip()
    phone = (phone or "").strip()
    city = (city or "").strip()
    about = (about or "").strip()

    if len(full_name) < 3:
        raise ValueError(
            "Name must contain at least 3 characters."
        )

    if len(city) < 2:
        raise ValueError(
            "Please enter a valid city."
        )

    # ==========================================================
    # DATA TO UPDATE
    # ==========================================================

    update_data = {
        "full_name": full_name,
        "phone": phone,
        "city": city,
        "about": about,
    }

    # ==========================================================
    # PROFILE IMAGE
    # ==========================================================

    if profile_image:

        profile_filename = (
            f"profile_{uuid4().hex}_{profile_image.filename}"
        )

        profile_path = os.path.join(
            PROFILE_UPLOAD_DIR,
            profile_filename,
        )

        with open(profile_path, "wb") as buffer:

            shutil.copyfileobj(
                profile_image.file,
                buffer
            )

        update_data["profile_image"] = (
            f"uploads/profile/{profile_filename}"
        )

    # ==========================================================
    # COVER IMAGE
    # ==========================================================

    if cover_image:

        cover_filename = (
            f"cover_{uuid4().hex}_{cover_image.filename}"
        )

        cover_path = os.path.join(
            PROFILE_UPLOAD_DIR,
            cover_filename,
        )

        with open(cover_path, "wb") as buffer:

            shutil.copyfileobj(
                cover_image.file,
                buffer
            )

        update_data["cover_image"] = (
            f"uploads/profile/{cover_filename}"
        )

    # ==========================================================
    # UPDATE DATABASE
    # ==========================================================

    await user_collection.update_one(
        {
            "_id": ObjectId(user_id)
        },
        {
            "$set": update_data
        }
    )

    # ==========================================================
    # GET UPDATED USER
    # ==========================================================

    user = await user_collection.find_one(
        {
            "_id": ObjectId(user_id)
        }
    )

    if not user:
        return None

    return serialize_user(user)