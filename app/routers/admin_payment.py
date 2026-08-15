from fastapi import APIRouter, Depends, HTTPException, Query

from app.dependencies.auth_dependencies import get_current_user
from app.schemas.payment_schema import PaymentResponse

from app.services.admin_payment_service import (
    get_all_admin_payments,
    get_admin_payment_details,
    search_admin_payments,
    delete_payment_admin,
)

from app.services.payment_service import approve_refund

router = APIRouter(
    prefix="/admin/payments",
    tags=["Admin Payments"]
)


# ==========================================
# View All Payments
# ==========================================

@router.get(
    "/",
    response_model=list[PaymentResponse]
)
async def admin_all_payments(
    current_user=Depends(get_current_user)
):

    if current_user["role"].lower() != "admin":
        raise HTTPException(
            status_code=403,
            detail="Only admin can access this endpoint."
        )

    return await get_all_admin_payments()


# ==========================================
# Search Payments
# ==========================================

@router.get(
    "/search",
    response_model=list[PaymentResponse]
)
async def admin_search_payments(

    payment_status: str | None = Query(None),
    payment_method: str | None = Query(None),

    current_user=Depends(get_current_user)
):

    if current_user["role"].lower() != "admin":
        raise HTTPException(
            status_code=403,
            detail="Only admin can access this endpoint."
        )

    return await search_admin_payments(
        payment_status,
        payment_method,
    )


# ==========================================
# Payment Details
# ==========================================

@router.get(
    "/{payment_id}",
    response_model=PaymentResponse
)
async def admin_payment_details(

    payment_id: str,

    current_user=Depends(get_current_user)

):

    if current_user["role"].lower() != "admin":
        raise HTTPException(
            status_code=403,
            detail="Only admin can access this endpoint."
        )

    payment = await get_admin_payment_details(
        payment_id
    )

    if payment is None:
        raise HTTPException(
            status_code=404,
            detail="Payment not found."
        )

    return payment


# ==========================================
# Approve Refund
# ==========================================

@router.put(
    "/{payment_id}/approve-refund",
    response_model=PaymentResponse
)
async def admin_approve_refund(

    payment_id: str,

    current_user=Depends(get_current_user)

):

    if current_user["role"].lower() != "admin":
        raise HTTPException(
            status_code=403,
            detail="Only admin can approve refunds."
        )

    payment = await approve_refund(
        payment_id
    )

    if payment is None:
        raise HTTPException(
            status_code=404,
            detail="Payment not found."
        )

    if payment == "invalid_status":
        raise HTTPException(
            status_code=400,
            detail="Refund is not pending approval."
        )

    return payment


# ==========================================
# Delete Payment
# ==========================================

@router.delete(
    "/{payment_id}"
)
async def admin_delete_payment(

    payment_id: str,

    current_user=Depends(get_current_user)

):

    if current_user["role"].lower() != "admin":
        raise HTTPException(
            status_code=403,
            detail="Only admin can access this endpoint."
        )

    result = await delete_payment_admin(
        payment_id
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Payment not found."
        )

    return {
        "message": "Payment deleted successfully."
    }