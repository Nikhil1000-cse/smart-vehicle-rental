from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies.auth_dependencies import get_current_user
from app.schemas.coupon_schema import CouponCreate, CouponResponse
from app.services.coupon_service import (
    create_coupon,
    get_all_coupons,
    get_coupon_by_code,
    update_coupon,
    delete_coupon,


)

router = APIRouter(
    prefix="/coupons",
    tags=["Coupons"]
)


@router.post(
    "/",
    response_model=CouponResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_coupon_api(
    coupon: CouponCreate,
    current_user=Depends(get_current_user)
):

    if current_user["role"] != "admin":
        raise HTTPException(
            status_code=403,
            detail="Only admin can create coupons."
        )

    result = await create_coupon(coupon)

    if result == "already_exists":
        raise HTTPException(
            status_code=409,
            detail="Coupon already exists."
        )

    if result == "expired":
        raise HTTPException(
            status_code=400,
            detail="Expiry date must be in the future."
        )

    return result

@router.get(
    "/",
    response_model=list[CouponResponse]
)
async def all_coupons(
    current_user=Depends(get_current_user)
):

    if current_user["role"] != "admin":
        raise HTTPException(
            status_code=403,
            detail="Only admin can view coupons."
        )

    return await get_all_coupons()

@router.get(
    "/{code}",
    response_model=CouponResponse
)
async def coupon_details(
    code: str,
    current_user=Depends(get_current_user)
):

    if current_user["role"] != "admin":
        raise HTTPException(
            status_code=403,
            detail="Only admin can view coupons."
        )

    coupon = await get_coupon_by_code(code)

    if coupon is None:
        raise HTTPException(
            status_code=404,
            detail="Coupon not found."
        )

    return coupon


@router.put("/{coupon_id}", response_model=CouponResponse)
async def edit_coupon(
    coupon_id: str,
    coupon: CouponCreate,
    current_user=Depends(get_current_user)
):

    if current_user["role"] != "admin":
        raise HTTPException(403, "Only admin can update coupons.")

    updated = await update_coupon(coupon_id, coupon)

    if updated is None:
        raise HTTPException(404, "Coupon not found.")

    return updated

@router.delete("/{coupon_id}")
async def remove_coupon(
    coupon_id: str,
    current_user=Depends(get_current_user)
):

    if current_user["role"] != "admin":
        raise HTTPException(403, "Only admin can delete coupons.")

    deleted = await delete_coupon(coupon_id)

    if deleted is None:
        raise HTTPException(404, "Coupon not found.")

    return {"message": "Coupon deleted successfully"}