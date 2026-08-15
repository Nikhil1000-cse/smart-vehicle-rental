from fastapi import APIRouter
from app.database.mongodb import user_collection
from app.database.mongodb import vehicle_collection
from app.services.vehicle_service import get_owner_garage

router = APIRouter(
    prefix="/owners",
    tags=["Owners"]
)


@router.get("/{city}")
async def get_owners_by_city(city: str):

    owners = []

    cursor = user_collection.find(
        {
            "role": "owner",
            "city": city,
            "is_active": True,
        }
    )

    async for owner in cursor:

        owner["id"] = str(owner["_id"])
        owner.pop("_id", None)
        owner.pop("password", None)
        owner.pop("reset_token", None)
        owner.pop("reset_token_expiry", None)

        owners.append(owner)

    return {
        "success": True,
        "count": len(owners),
        "data": owners,
    }





@router.get("/{owner_id}/vehicles")
async def get_owner_vehicles(owner_id: str):

    vehicles = []

    cursor = vehicle_collection.find(
        {
            "owner_id": owner_id,
            "is_available": True
        }
    )

    async for vehicle in cursor:

        vehicle["id"] = str(vehicle["_id"])
        vehicle.pop("_id", None)

        vehicles.append(vehicle)

    return {
        "success": True,
        "count": len(vehicles),
        "data": vehicles
    }




@router.get("/garage/{owner_id}")
async def owner_garage(owner_id: str):

    data = await get_owner_garage(owner_id)

    if data is None:
        return {
            "success": False,
            "message": "Owner not found"
        }

    return {
        "success": True,
        "data": data
    }