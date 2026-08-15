from datetime import datetime


def create_notification_document(
    user_id: str,
    title: str,
    message: str
):

    return {
        "user_id": user_id,
        "title": title,
        "message": message,
        "is_read": False,
        "created_at": datetime.utcnow()
    }