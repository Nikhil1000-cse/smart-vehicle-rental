from datetime import datetime
from bson import ObjectId
from bson.errors import InvalidId

from app.database.mongodb import notification_collection


# ============================================================
# CREATE NOTIFICATION
# ============================================================

async def create_notification(
    user_id: str,
    title: str,
    message: str,
    notification_type: str,
):
    notification = {
        "user_id": user_id,
        "title": title,
        "message": message,
        "type": notification_type,
        "is_read": False,
        "created_at": datetime.utcnow(),
    }

    result = await notification_collection.insert_one(
        notification
    )

    return {
        "id": str(result.inserted_id),
        "message": "Notification created successfully.",
    }


# ============================================================
# GET MY NOTIFICATIONS
# ============================================================

async def get_my_notifications(
    user_id: str
):

    notifications = []

    cursor = (
        notification_collection
        .find(
            {
                "user_id": user_id
            }
        )
        .sort(
            "created_at",
            -1
        )
    )

    async for notification in cursor:

        notification["_id"] = str(
            notification["_id"]
        )

        notifications.append(
            notification
        )

    return notifications


# ============================================================
# MARK ONE NOTIFICATION AS READ
# ============================================================

async def mark_notification_read(
    notification_id: str,
    user_id: str
):

    # --------------------------------------------------------
    # Validate ObjectId
    # --------------------------------------------------------

    try:

        object_id = ObjectId(
            notification_id
        )

    except (InvalidId, TypeError):

        return None

    # --------------------------------------------------------
    # Find notification
    # --------------------------------------------------------

    notification = await notification_collection.find_one(
        {
            "_id": object_id
        }
    )

    if notification is None:

        return None

    # --------------------------------------------------------
    # Security check
    # --------------------------------------------------------

    if str(
        notification.get("user_id")
    ) != str(user_id):

        return "forbidden"

    # --------------------------------------------------------
    # Mark as read
    # --------------------------------------------------------

    await notification_collection.update_one(
        {
            "_id": object_id,
            "user_id": user_id,
        },
        {
            "$set": {
                "is_read": True
            }
        },
    )

    # --------------------------------------------------------
    # Return updated notification
    # --------------------------------------------------------

    notification["is_read"] = True

    notification["_id"] = str(
        notification["_id"]
    )

    return notification


# ============================================================
# MARK ALL NOTIFICATIONS AS READ
# ============================================================

async def mark_all_notifications_read(
    user_id: str
):

    result = await notification_collection.update_many(
        {
            "user_id": user_id,
            "is_read": False,
        },
        {
            "$set": {
                "is_read": True
            }
        },
    )

    return {
        "message": "All notifications marked as read.",
        "updated": result.modified_count,
    }


# ============================================================
# DELETE NOTIFICATION
# ============================================================

async def delete_notification(
    notification_id: str,
    user_id: str
):

    # --------------------------------------------------------
    # Validate ObjectId
    # --------------------------------------------------------

    try:

        object_id = ObjectId(
            notification_id
        )

    except (InvalidId, TypeError):

        return None

    # --------------------------------------------------------
    # Find notification
    # --------------------------------------------------------

    notification = await notification_collection.find_one(
        {
            "_id": object_id
        }
    )

    if notification is None:

        return None

    # --------------------------------------------------------
    # Security check
    # --------------------------------------------------------

    if str(
        notification.get("user_id")
    ) != str(user_id):

        return "forbidden"

    # --------------------------------------------------------
    # Delete
    # --------------------------------------------------------

    result = await notification_collection.delete_one(
        {
            "_id": object_id,
            "user_id": user_id,
        }
    )

    if result.deleted_count == 0:

        return None

    return {
        "message": "Notification deleted successfully."
    }


# ============================================================
# UNREAD NOTIFICATION COUNT
# ============================================================

async def unread_notification_count(
    user_id: str
):

    count = await notification_collection.count_documents(
        {
            "user_id": user_id,
            "is_read": False,
        }
    )

    return {
        "unread": count
    }