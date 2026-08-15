from fastapi import APIRouter, Depends, HTTPException, Query

from app.dependencies.auth_dependencies import get_current_admin
from app.services.admin_user_service import (
    get_all_users,
    get_user,
    change_status,
    delete_user,
)

router = APIRouter(
    prefix="/admin/users",
    tags=["Admin Users"]
)


@router.get("")
async def users(
    search: str = Query(default=""),
    role: str = Query(default=""),
    status: str = Query(default=""),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1),
    current_user=Depends(get_current_admin),
):
    return await get_all_users(
        search=search,
        role=role,
        status=status,
        page=page,
        limit=limit,
    )


@router.get("/{user_id}")
async def user_details(
    user_id: str,
    current_user=Depends(get_current_admin),
):
    user = await get_user(user_id)

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return user


@router.patch("/{user_id}/status")
async def update_status(
    user_id: str,
    current_user=Depends(get_current_admin),
):
    status = await change_status(user_id)

    if status is None:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return {
        "message": "Status updated",
        "is_active": status
    }


@router.delete("/{user_id}")
async def remove_user(
    user_id: str,
    current_user=Depends(get_current_admin),
):
    deleted = await delete_user(user_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return {
        "message": "User deleted"
    }