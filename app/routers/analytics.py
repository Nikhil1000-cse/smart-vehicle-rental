from fastapi import APIRouter, Depends, HTTPException

from app.dependencies.auth_dependencies import get_current_user

from app.services.analytics_service import (
    admin_dashboard,
    owner_dashboard
)

router = APIRouter(
    prefix="/analytics",
    tags=["Analytics"]
)

@router.get("/admin")
async def admin_stats(
    current_user=Depends(get_current_user)
):

    if current_user["role"] != "admin":
        raise HTTPException(
            status_code=403,
            detail="Access denied."
        )

    return await admin_dashboard()


@router.get("/owner")
async def owner_stats(
    current_user=Depends(get_current_user)
):

    if current_user["role"] != "owner":
        raise HTTPException(
            status_code=403,
            detail="Access denied."
        )

    return await owner_dashboard(
        current_user["id"]
    )