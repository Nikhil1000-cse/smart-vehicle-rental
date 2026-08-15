from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies.auth_dependencies import get_current_user
from app.schemas.favorite_schema import FavoriteResponse
from app.services.favorite_service import( 
    add_to_favorites,
    get_my_favorites,
    remove_from_favorites,


)

router = APIRouter(
    prefix="/favorites",
    tags=["Favorites"]
)


@router.post(
    "/{vehicle_id}",
    response_model=FavoriteResponse,
    status_code=status.HTTP_201_CREATED
)
async def add_favorite(
    vehicle_id: str,
    current_user=Depends(get_current_user)
):

    result = await add_to_favorites(
        vehicle_id,
        current_user["id"]
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Vehicle not found."
        )

    if result == "already_exists":
        raise HTTPException(
            status_code=409,
            detail="Vehicle already added to favorites."
        )

    return result


@router.get("/my")
async def my_favorites(
    current_user=Depends(get_current_user)
):

    return await get_my_favorites(
        current_user["id"]
    )

@router.delete("/{vehicle_id}")
async def delete_favorite(
    vehicle_id: str,
    current_user=Depends(get_current_user)
):

    result = await remove_from_favorites(
        vehicle_id,
        current_user["id"]
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Favorite not found."
        )

    return {
        "message": "Vehicle removed from favorites successfully."
    }