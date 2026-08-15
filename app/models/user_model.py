from datetime import datetime, timezone


def create_user_document(user_data: dict) -> dict:

    return {
    "full_name": user_data["full_name"],
    "email": user_data["email"],
    "phone": user_data["phone"],
    "password": user_data["password"],
    "role": user_data["role"],

    "is_active": True,
    "is_verified": False,

    # New Fields
    "profile_image": None,
    "cover_image": None,
    "city": None,
    "about": None,

    "reset_token": None,
    "reset_token_expiry": None,

    "created_at": datetime.now(timezone.utc)
}

from bson import ObjectId

def serialize_user(user):

    if not user:
        return None

    user["id"] = str(user["_id"])
    user.pop("_id", None)

    return user