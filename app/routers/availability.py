from fastapi import APIRouter

from app.services.availability_service import (
    get_vehicle_availability
)

router = APIRouter(
    prefix="/availability",
    tags=["Availability"]
)

@router.get("/{vehicle_id}")
async def availability(vehicle_id: str):

    return await get_vehicle_availability(vehicle_id)