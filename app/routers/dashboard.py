from fastapi import APIRouter, Depends,HTTPException

from app.dependencies.auth_dependencies import get_current_user
from app.services.dashboard_service import (
    customer_dashboard,
    owner_dashboard,
    admin_dashboard,


)

router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"]
)

@router.get("/customer")
async def customer_stats(
    current_user=Depends(get_current_user)
):

    return await customer_dashboard(
        current_user["id"]
    )

@router.get("/owner")
async def owner_stats(
    current_user=Depends(get_current_user)
):

    return await owner_dashboard(
        current_user["id"]
    )

@router.get("/admin")
async def admin_stats(
    current_user=Depends(get_current_user)
):

    if current_user["role"] != "admin":
        raise HTTPException(
            status_code=403,
            detail="Only admin can access this dashboard."
        )

    return await admin_dashboard()