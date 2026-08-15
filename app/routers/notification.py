from fastapi import APIRouter, Depends, HTTPException

from app.dependencies.auth_dependencies import (
    get_current_user
)

from app.services.notification_service import (
    get_my_notifications,
    mark_notification_read,
    mark_all_notifications_read,
    delete_notification,
    unread_notification_count,
)

from app.schemas.notification_schema import (
    NotificationResponse
)


router = APIRouter(
    prefix="/notifications",
    tags=["Notifications"]
)


# ============================================================
# GET MY NOTIFICATIONS
# ============================================================

@router.get(
    "/my",
    response_model=list[NotificationResponse]
)
async def my_notifications(
    current_user=Depends(
        get_current_user
    )
):

    return await get_my_notifications(
        current_user["id"]
    )


# ============================================================
# UNREAD COUNT
# ============================================================

@router.get(
    "/unread-count"
)
async def unread_count(
    current_user=Depends(
        get_current_user
    )
):

    return await unread_notification_count(
        current_user["id"]
    )


# ============================================================
# MARK ONE NOTIFICATION AS READ
# ============================================================

@router.put(
    "/{notification_id}/read",
    response_model=NotificationResponse
)
async def read_notification(
    notification_id: str,
    current_user=Depends(
        get_current_user
    )
):

    result = await mark_notification_read(
        notification_id,
        current_user["id"]
    )

    # --------------------------------------------------------
    # Notification not found
    # --------------------------------------------------------

    if result is None:

        raise HTTPException(
            status_code=404,
            detail="Notification not found."
        )

    # --------------------------------------------------------
    # User does not own notification
    # --------------------------------------------------------

    if result == "forbidden":

        raise HTTPException(
            status_code=403,
            detail="Access denied."
        )

    return result


# ============================================================
# MARK ALL AS READ
# ============================================================

@router.put(
    "/read-all"
)
async def read_all_notifications(
    current_user=Depends(
        get_current_user
    )
):

    return await mark_all_notifications_read(
        current_user["id"]
    )


# ============================================================
# DELETE NOTIFICATION
# ============================================================

@router.delete(
    "/{notification_id}"
)
async def remove_notification(
    notification_id: str,
    current_user=Depends(
        get_current_user
    )
):

    result = await delete_notification(
        notification_id,
        current_user["id"]
    )

    # --------------------------------------------------------
    # Notification not found
    # --------------------------------------------------------

    if result is None:

        raise HTTPException(
            status_code=404,
            detail="Notification not found."
        )

    # --------------------------------------------------------
    # User does not own notification
    # --------------------------------------------------------

    if result == "forbidden":

        raise HTTPException(
            status_code=403,
            detail="Access denied."
        )

    return result