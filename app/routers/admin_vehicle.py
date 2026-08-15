from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.dependencies.auth_dependencies import get_current_user
from app.schemas.vehicle_schemas import VehicleUpdate, VehicleResponse

from app.services.admin_vehicle_service import (
    get_all_admin_vehicles,
    get_admin_vehicle,
    approve_vehicle,
    reject_vehicle,
    suspend_vehicle,
    delete_admin_vehicle,
    update_admin_vehicle,
)

router = APIRouter(
    prefix="/admin/vehicles",
    tags=["Admin Vehicle Management"],
)


def check_admin(current_user):
    if current_user["role"] != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admin can access this resource.",
        )


@router.get("/")
async def admin_all_vehicles(
    search: str = Query(default=""),
    status_filter: str = Query(default="", alias="status"),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
    current_user=Depends(get_current_user),
):

    check_admin(current_user)

    return await get_all_admin_vehicles(
        search=search,
        status=status_filter,
        page=page,
        limit=limit,
    )


@router.get(
    "/{vehicle_id}",
)
async def admin_vehicle_details(
    vehicle_id: str,
    current_user=Depends(get_current_user),
):

    check_admin(current_user)

    vehicle = await get_admin_vehicle(vehicle_id)

    if vehicle is None:
        raise HTTPException(
            status_code=404,
            detail="Vehicle not found",
        )

    return vehicle


@router.patch(
    "/{vehicle_id}/approve",
    response_model=VehicleResponse,
)
async def admin_approve_vehicle(
    vehicle_id: str,
    current_user=Depends(get_current_user),
):

    check_admin(current_user)

    vehicle = await approve_vehicle(vehicle_id)

    if vehicle is None:
        raise HTTPException(
            status_code=404,
            detail="Vehicle not found",
        )

    return vehicle


@router.patch(
    "/{vehicle_id}/reject",
    response_model=VehicleResponse,
)
async def admin_reject_vehicle(
    vehicle_id: str,
    current_user=Depends(get_current_user),
):

    check_admin(current_user)

    vehicle = await reject_vehicle(vehicle_id)

    if vehicle is None:
        raise HTTPException(
            status_code=404,
            detail="Vehicle not found",
        )

    return vehicle


@router.patch(
    "/{vehicle_id}/suspend",
    response_model=VehicleResponse,
)
async def admin_suspend_vehicle(
    vehicle_id: str,
    current_user=Depends(get_current_user),
):

    check_admin(current_user)

    vehicle = await suspend_vehicle(vehicle_id)

    if vehicle is None:
        raise HTTPException(
            status_code=404,
            detail="Vehicle not found",
        )

    return vehicle


@router.put(
    "/{vehicle_id}",
    response_model=VehicleResponse,
)
async def admin_edit_vehicle(
    vehicle_id: str,
    vehicle: VehicleUpdate,
    current_user=Depends(get_current_user),
):

    check_admin(current_user)

    updated = await update_admin_vehicle(
        vehicle_id,
        vehicle,
    )

    if updated is None:
        raise HTTPException(
            status_code=404,
            detail="Vehicle not found",
        )

    return updated


@router.delete(
    "/{vehicle_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def admin_delete_vehicle(
    vehicle_id: str,
    current_user=Depends(get_current_user),
):

    check_admin(current_user)

    deleted = await delete_admin_vehicle(vehicle_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Vehicle not found",
        )

    return