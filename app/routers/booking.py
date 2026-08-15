from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies.auth_dependencies import get_current_user
from app.schemas.booking_schema import BookingCreate, BookingResponse , BookingUpdate
from app.services.booking_service import(
    book_vehicle,
    get_my_bookings,
    get_owner_bookings,
    update_booking_status,
    cancel_booking,
    start_trip,
    complete_trip,
    get_booking_documents,
    

)

router = APIRouter(
    prefix="/bookings",
    tags=["Bookings"]
)

@router.post(
    "/",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_booking(
    booking: BookingCreate,
    current_user=Depends(get_current_user)
):

    result = await book_vehicle(
        booking,
        current_user["id"]
    )

    if result == "documents_required":
        raise HTTPException(
            status_code=400,
            detail="Please upload your Aadhaar and Driving License before booking any vehicle."
    )

    if result == "invalid_coupon":
     raise HTTPException(
        status_code=404,
        detail="Coupon not found."
    )

    if result == "coupon_expired":
     raise HTTPException(
        status_code=400,
        detail="Coupon has expired."
    )

    if result == "coupon_limit_reached":
        raise HTTPException(
        status_code=400,
        detail="Coupon usage limit reached."
    )

    if result == "minimum_amount_not_met":
     raise HTTPException(
        status_code=400,
        detail="Minimum booking amount not met."
    )

    if result == "own_vehicle":
      raise HTTPException(
        status_code=403,
        detail="You cannot book your own vehicle."
    )

    if result == "past_date":
      raise HTTPException(
        status_code=400,
        detail="Start date cannot be in the past."
    )
    if result == "already_booked":
      raise HTTPException(
        status_code=409,
        detail="Vehicle is already booked for the selected dates."
    )

    if result == "unavailable":
     raise HTTPException(
        status_code=400,
        detail="Vehicle is currently unavailable."
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Vehicle not found"
        )

    if result == "invalid_dates":
        raise HTTPException(
            status_code=400,
            detail="End date must be after start date"
        )

    return result

@router.get(
    "/my",
    response_model=list[BookingResponse]
)
async def my_bookings(
    current_user=Depends(get_current_user)
):

    return await get_my_bookings(
        current_user["id"]
    )


@router.get(
    "/owner",
    response_model=list[BookingResponse]
)
async def owner_bookings(
    current_user=Depends(get_current_user)
):

    return await get_owner_bookings(
        current_user["id"]
    )

@router.put(
    "/{booking_id}/accept",
    response_model=BookingResponse
)
async def accept_booking(
    booking_id: str,
    current_user=Depends(get_current_user)
):

    booking = await update_booking_status(
        booking_id,
        current_user["id"],
        "Accepted"
    )

    if booking is None:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )

    if booking == "forbidden":
        raise HTTPException(
            status_code=403,
            detail="You cannot update this booking"
        )

    return booking


@router.put(
    "/{booking_id}/reject",
    response_model=BookingResponse
)
async def reject_booking(
    booking_id: str,
    current_user=Depends(get_current_user)
):

    booking = await update_booking_status(
        booking_id,
        current_user["id"],
        "Rejected"
    )

    if booking is None:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )

    if booking == "forbidden":
        raise HTTPException(
            status_code=403,
            detail="You cannot update this booking"
        )

    return booking

@router.put(
    "/{booking_id}/cancel",
    response_model=BookingResponse
)
async def cancel_my_booking(
    booking_id: str,
    data: BookingUpdate,
    current_user=Depends(get_current_user)
):

    result = await cancel_booking(
        booking_id=booking_id,
        customer_id=current_user["id"],
        reason=data.cancellation_reason
    )

    # =========================================================
    # BOOKING NOT FOUND
    # =========================================================

    if result is None:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found."
        )

    # =========================================================
    # INVALID BOOKING ID
    # =========================================================

    if result == "invalid_booking_id":

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid booking ID."
        )

    # =========================================================
    # WRONG CUSTOMER
    # =========================================================

    if result == "forbidden":

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only cancel your own booking."
        )

    # =========================================================
    # ALREADY CANCELLED
    # =========================================================

    if result == "already_cancelled":

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Booking is already cancelled."
        )

    # =========================================================
    # CANNOT CANCEL
    # =========================================================

    if result == "cannot_cancel":

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "This booking cannot be cancelled. "
                "Only Pending or Accepted bookings can be cancelled."
            )
        )

    # =========================================================
    # INVALID START DATE
    # =========================================================

    if result == "invalid_start_date":

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Booking has an invalid start date."
        )

    # =========================================================
    # SUCCESS
    # =========================================================

    return result


@router.put(
    "/{booking_id}/start",
    response_model=BookingResponse
)
async def start_booking_trip(
    booking_id: str,
    current_user=Depends(get_current_user)
):

    # Owner only
    if current_user["role"] != "owner":
        raise HTTPException(
            status_code=403,
            detail="Only vehicle owner can start the trip."
        )

    result = await start_trip(
        booking_id,
        current_user["id"]
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Booking not found."
        )

    if result == "forbidden":
        raise HTTPException(
            status_code=403,
            detail="You cannot start this booking."
        )

    if result == "invalid_status":
        raise HTTPException(
            status_code=400,
            detail="Only accepted bookings can be started."
        )

    if result == "payment_required":
        raise HTTPException(
            status_code=400,
            detail="Customer must complete payment before the trip can start."
        )

    return result

@router.put(
    "/{booking_id}/complete",
    response_model=BookingResponse
)
async def complete_booking_trip(
    booking_id: str,
    current_user=Depends(get_current_user)
):

    # Owner only
    if current_user["role"] != "owner":
        raise HTTPException(
            status_code=403,
            detail="Only vehicle owner can complete the trip."
        )

    result = await complete_trip(
        booking_id,
        current_user["id"]
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Booking not found."
        )

    if result == "forbidden":
        raise HTTPException(
            status_code=403,
            detail="You cannot complete this booking."
        )

    if result == "invalid_status":
        raise HTTPException(
            status_code=400,
            detail="Only ongoing trips can be completed."
        )

    return result


@router.get(
    "/{booking_id}/documents"
)
async def booking_documents(
    booking_id: str,
    current_user=Depends(get_current_user),
):

    if current_user["role"] != "owner":
        raise HTTPException(
            status_code=403,
            detail="Only owner can view customer documents."
        )

    result = await get_booking_documents(
        booking_id,
        current_user["id"],
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Booking not found."
        )

    if result == "forbidden":
        raise HTTPException(
            status_code=403,
            detail="This booking doesn't belong to you."
        )

    if result == "documents_not_uploaded":
        raise HTTPException(
            status_code=404,
            detail="Customer has not uploaded documents."
        )

    return {
        "success": True,
        "data": result
    }