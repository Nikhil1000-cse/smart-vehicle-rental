from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies.auth_dependencies import get_current_user
from app.schemas.maintenance_schema import (
    MaintenanceCreate,
    MaintenanceUpdate,
    MaintenanceResponse
)

from app.services.maintenance_service import (
    create_maintenance,
    get_my_maintenance,
    get_vehicle_maintenance,
    update_maintenance,
    complete_maintenance,
    delete_maintenance
)

router = APIRouter(
    prefix="/maintenance",
    tags=["Maintenance"]
)


@router.post(
    "/",
    response_model=MaintenanceResponse,
    status_code=status.HTTP_201_CREATED
)
async def add_maintenance(
    maintenance: MaintenanceCreate,
    current_user=Depends(get_current_user)
):

    result = await create_maintenance(
        maintenance,
        current_user["id"]
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Vehicle not found."
        )

    if result == "forbidden":
        raise HTTPException(
            status_code=403,
            detail="You can maintain only your own vehicle."
        )

    return result


@router.get(
    "/my",
    response_model=list[MaintenanceResponse]
)
async def my_maintenance(
    current_user=Depends(get_current_user)
):

    return await get_my_maintenance(
        current_user["id"]
    )


@router.get(
    "/vehicle/{vehicle_id}",
    response_model=list[MaintenanceResponse]
)
async def vehicle_maintenance(vehicle_id: str):

    return await get_vehicle_maintenance(vehicle_id)


@router.put(
    "/{maintenance_id}",
    response_model=MaintenanceResponse
)
async def edit_maintenance(
    maintenance_id: str,
    maintenance: MaintenanceUpdate,
    current_user=Depends(get_current_user)
):

    result = await update_maintenance(
        maintenance_id,
        maintenance,
        current_user["id"]
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Maintenance record not found."
        )

    if result == "forbidden":
        raise HTTPException(
            status_code=403,
            detail="Permission denied."
        )

    return result


@router.patch(
    "/{maintenance_id}/complete"
)
async def finish_maintenance(
    maintenance_id: str,
    current_user=Depends(get_current_user)
):

    result = await complete_maintenance(
        maintenance_id,
        current_user["id"]
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Maintenance record not found."
        )

    if result == "forbidden":
        raise HTTPException(
            status_code=403,
            detail="Permission denied."
        )

    return {
        "message": "Maintenance completed successfully."
    }


@router.delete(
    "/{maintenance_id}"
)
async def remove_maintenance(
    maintenance_id: str,
    current_user=Depends(get_current_user)
):

    result = await delete_maintenance(
        maintenance_id,
        current_user["id"]
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Maintenance record not found."
        )

    if result == "forbidden":
        raise HTTPException(
            status_code=403,
            detail="Permission denied."
        )

    return {
        "message": "Maintenance record deleted successfully."
    }