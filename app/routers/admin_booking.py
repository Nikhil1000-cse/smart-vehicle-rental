from fastapi import APIRouter, Depends, HTTPException, Query

from app.dependencies.auth_dependencies import get_current_user
from app.schemas.booking_schema import BookingResponse
from app.services.admin_booking_service import (
    get_all_bookings,
    get_booking_details,
    update_booking_status_admin,
    delete_booking_admin,
    search_bookings,
)

router = APIRouter(
    prefix="/admin/bookings",
    tags=["Admin Bookings"],
)


# -----------------------------
# View All Bookings
# -----------------------------
@router.get(
    "/",
    response_model=list[BookingResponse]
)
async def admin_all_bookings(
    current_user=Depends(get_current_user)
):

    if current_user["role"].lower() != "admin":
        raise HTTPException(
            status_code=403,
            detail="Only admin can access this endpoint."
        )

    return await get_all_bookings()


# -----------------------------
# Search / Filter Bookings
# -----------------------------
@router.get(
    "/search",
    response_model=list[BookingResponse]
)
async def admin_search_bookings(
    status: str | None = Query(None),
    payment_status: str | None = Query(None),
    current_user=Depends(get_current_user)
):

    if current_user["role"].lower() != "admin":
        raise HTTPException(
            status_code=403,
            detail="Only admin can access this endpoint."
        )

    return await search_bookings(
        status,
        payment_status,
    )


# -----------------------------
# Booking Details
# -----------------------------
@router.get(
    "/{booking_id}",
    response_model=BookingResponse
)
async def admin_booking_details(
    booking_id: str,
    current_user=Depends(get_current_user)
):

    if current_user["role"].lower() != "admin":
        raise HTTPException(
            status_code=403,
            detail="Only admin can access this endpoint."
        )

    booking = await get_booking_details(
        booking_id
    )

    if booking is None:
        raise HTTPException(
            status_code=404,
            detail="Booking not found."
        )

    return booking


# -----------------------------
# Update Booking Status
# -----------------------------
@router.put(
    "/{booking_id}/status",
    response_model=BookingResponse
)
async def admin_update_booking_status(
    booking_id: str,
    status: str,
    current_user=Depends(get_current_user)
):

    if current_user["role"].lower() != "admin":
        raise HTTPException(
            status_code=403,
            detail="Only admin can access this endpoint."
        )

    booking = await update_booking_status_admin(
        booking_id,
        status,
    )

    if booking is None:
        raise HTTPException(
            status_code=404,
            detail="Booking not found."
        )

    return booking


# -----------------------------
# Delete Booking
# -----------------------------
@router.delete(
    "/{booking_id}"
)
async def admin_delete_booking(
    booking_id: str,
    current_user=Depends(get_current_user)
):

    if current_user["role"].lower() != "admin":
        raise HTTPException(
            status_code=403,
            detail="Only admin can access this endpoint."
        )

    result = await delete_booking_admin(
        booking_id
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Booking not found."
        )

    return {
        "message": "Booking deleted successfully."
    }