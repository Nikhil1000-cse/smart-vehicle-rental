from fastapi import APIRouter, Depends, HTTPException, status
from bson import ObjectId
from app.dependencies.auth_dependencies import get_current_user
from app.schemas.review_schema import (
    ReviewCreate,
    ReviewUpdate,
    ReviewResponse,
    VehicleReviewResponse
)
from app.services.review_service import (
    add_review,
    get_vehicle_reviews,
    get_my_reviews,
    update_review,
    delete_review,

)

router = APIRouter(
    prefix="/reviews",
    tags=["Reviews"]
)


@router.post(
    "/",
    response_model=ReviewResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_review(
    review: ReviewCreate,
    current_user=Depends(get_current_user)
):

    result = await add_review(
        review,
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
            detail="You can only review your own booking."
        )

    if result == "wrong_vehicle":
        raise HTTPException(
            status_code=400,
            detail="Booking does not belong to this vehicle."
        )

    if result == "already_reviewed":
        raise HTTPException(
            status_code=409,
            detail="Review already exists for this booking."
        )

    if result == "booking_not_completed":
        raise HTTPException(
            status_code=400,
            detail="You can review only completed bookings."
        )

    return result

@router.get(
    "/my",
    response_model=list[ReviewResponse]
)
async def my_reviews(
    current_user=Depends(get_current_user)
):

    return await get_my_reviews(
        current_user["id"]
    )

@router.get(
    "/vehicle/{vehicle_id}",
    response_model=VehicleReviewResponse
)
async def vehicle_reviews(
    vehicle_id: str
):

    if not ObjectId.is_valid(vehicle_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid vehicle ID."
        )

    return await get_vehicle_reviews(
        vehicle_id
    )

@router.get(
    "/vehicle/{vehicle_id}",
    response_model=VehicleReviewResponse
)
async def vehicle_reviews(
    vehicle_id: str
):

    return await get_vehicle_reviews(
        vehicle_id
    )

@router.put(
    "/{review_id}",
    response_model=ReviewResponse
)
async def edit_review(
    review_id: str,
    review: ReviewUpdate,
    current_user=Depends(get_current_user)
):

    result = await update_review(
        review_id,
        review,
        current_user["id"]
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Review not found."
        )

    if result == "forbidden":
        raise HTTPException(
            status_code=403,
            detail="You can only edit your own review."
        )

    return result


@router.delete(
    "/{review_id}",
    status_code=status.HTTP_200_OK
)
async def remove_review(
    review_id: str,
    current_user=Depends(get_current_user)
):

    result = await delete_review(
        review_id,
        current_user["id"]
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Review not found."
        )

    if result == "forbidden":
        raise HTTPException(
            status_code=403,
            detail="You can only delete your own review."
        )

    return {
        "message": "Review deleted successfully."
    }