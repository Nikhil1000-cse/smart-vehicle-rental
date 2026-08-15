from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies.auth_dependencies import get_current_user
from app.schemas.payment_schema import (
    PaymentCreate,
    PaymentResponse
)
from app.services.payment_service import (
    pay_booking,
    get_my_payments,
    get_owner_payments,
    get_payment_details,
    get_all_payments,
    approve_refund
)


router = APIRouter(
    prefix="/payments",
    tags=["Payments"]
)


@router.post(
    "/pay/{booking_id}",
    response_model=PaymentResponse,
    status_code=status.HTTP_201_CREATED
)
async def make_payment(
    booking_id: str,
    payment: PaymentCreate,
    current_user=Depends(get_current_user)
):

    result = await pay_booking(
        booking_id,
        current_user["id"],
        payment.payment_method
    )

    if result is None:
        raise HTTPException(
        status_code=404,
        detail="Booking not found."
    )

    if result == "forbidden":
     raise HTTPException(
        status_code=403,
        detail="You are not allowed to pay for this booking."
    )

    if result == "booking_not_accepted":
     raise HTTPException(
        status_code=400,
        detail="Booking must be accepted before payment."
    )

    if result == "already_paid":
     raise HTTPException(
        status_code=400,
        detail="This booking has already been paid."
    )

    if result == "invalid_amount":
        raise HTTPException(
        status_code=400,
        detail="Invalid booking amount."
    )

    return result

@router.get(
    "/my",
    response_model=list[PaymentResponse]
)
async def my_payments(
    current_user=Depends(get_current_user)
):

    return await get_my_payments(
        current_user["id"]
    )

@router.get(
    "/owner",
    response_model=list[PaymentResponse]
)
async def owner_payments(
    current_user=Depends(get_current_user)
):

    if current_user["role"] != "owner":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only vehicle owners can access owner payments."
        )

    return await get_owner_payments(
        current_user["id"]
    )

@router.get("/all")
async def all_payments(

    current_user=Depends(get_current_user)

):

    if current_user["role"] != "admin":
        raise HTTPException(
            status_code=403,
            detail="Only admin can access all payments."
        )

    payments = await get_all_payments()

    return payments

@router.get(
    "/{payment_id}",
    response_model=PaymentResponse
)
async def payment_details(
    payment_id: str,
    current_user=Depends(get_current_user)
):

    result = await get_payment_details(
        payment_id,
        current_user["id"]
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Payment not found."
        )

    if result == "forbidden":
        raise HTTPException(
            status_code=403,
            detail="You can only view your own payment."
        )

    return result

@router.put("/refund/{payment_id}/approve")
async def approve_payment_refund(

    payment_id: str,

    current_user=Depends(get_current_user)

):

    if current_user["role"] != "admin":
        raise HTTPException(
            status_code=403,
            detail="Only admin can approve refunds."
        )

    result = await approve_refund(payment_id)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Payment not found."
        )

    if result == "invalid_status":
        raise HTTPException(
            status_code=400,
            detail="Refund is not waiting for approval."
        )

    return result