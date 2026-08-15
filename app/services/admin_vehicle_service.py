from bson import ObjectId
from pymongo import ReturnDocument

from app.database.mongodb import db

vehicles_collection = db.vehicles
users_collection = db.users


async def get_all_admin_vehicles(
    search: str = "",
    status: str = "",
    page: int = 1,
    limit: int = 10,
):
    filters = {}

    if status:
        filters["status"] = status

    if search:

        filters["$or"] = [

            {
                "brand": {
                    "$regex": search,
                    "$options": "i",
                }
            },

            {
                "model": {
                    "$regex": search,
                    "$options": "i",
                }
            },

            {
                "location": {
                    "$regex": search,
                    "$options": "i",
                }
            },
        ]

    total = await vehicles_collection.count_documents(filters)

    skip = (page - 1) * limit

    vehicles = []

    cursor = (
        vehicles_collection.find(filters)
        .sort("created_at", -1)
        .skip(skip)
        .limit(limit)
    )

    async for vehicle in cursor:

        owner = await users_collection.find_one(
            {
                "_id": ObjectId(vehicle["owner_id"])
            }
        )

        vehicle["id"] = str(vehicle["_id"])
        vehicle.pop("_id")

        if owner:
            vehicle["owner_name"] = owner.get("full_name")
            vehicle["owner_email"] = owner.get("email")
        else:
            vehicle["owner_name"] = "Unknown"
            vehicle["owner_email"] = ""

        vehicles.append(vehicle)

    return {
        "vehicles": vehicles,
        "page": page,
        "limit": limit,
        "total": total,
        "total_pages": (total + limit - 1) // limit,
    }


async def get_admin_vehicle(vehicle_id: str):

    vehicle = await vehicles_collection.find_one(
        {
            "_id": ObjectId(vehicle_id)
        }
    )

    if not vehicle:
        return None

    owner = await users_collection.find_one(
        {
            "_id": ObjectId(vehicle["owner_id"])
        }
    )

    vehicle["id"] = str(vehicle["_id"])
    vehicle.pop("_id")

    if owner:
        vehicle["owner"] = {
            "id": str(owner["_id"]),
            "name": owner.get("full_name"),
            "email": owner.get("email"),
            "phone": owner.get("phone"),
        }

    return vehicle


async def approve_vehicle(vehicle_id: str):

    vehicle = await vehicles_collection.find_one_and_update(
        {
            "_id": ObjectId(vehicle_id)
        },
        {
            "$set": {
                "status": "Approved"
            }
        },
        return_document=ReturnDocument.AFTER,
    )

    if vehicle is None:
        return None

    vehicle["id"] = str(vehicle["_id"])
    vehicle.pop("_id")

    return vehicle


async def reject_vehicle(vehicle_id: str):

    vehicle = await vehicles_collection.find_one_and_update(
        {
            "_id": ObjectId(vehicle_id)
        },
        {
            "$set": {
                "status": "Rejected"
            }
        },
        return_document=ReturnDocument.AFTER,
    )

    if vehicle is None:
        return None

    vehicle["id"] = str(vehicle["_id"])
    vehicle.pop("_id")

    return vehicle


async def suspend_vehicle(vehicle_id: str):

    vehicle = await vehicles_collection.find_one_and_update(
        {
            "_id": ObjectId(vehicle_id)
        },
        {
            "$set": {
                "status": "Suspended"
            }
        },
        return_document=ReturnDocument.AFTER,
    )

    if vehicle is None:
        return None

    vehicle["id"] = str(vehicle["_id"])
    vehicle.pop("_id")

    return vehicle


async def delete_admin_vehicle(vehicle_id: str):

    vehicle = await vehicles_collection.find_one(
        {
            "_id": ObjectId(vehicle_id)
        }
    )

    if vehicle is None:
        return False

    await vehicles_collection.delete_one(
        {
            "_id": ObjectId(vehicle_id)
        }
    )

    return True


async def update_admin_vehicle(
    vehicle_id: str,
    vehicle_data,
):

    update_data = vehicle_data.model_dump(exclude_unset=True)

    vehicle = await vehicles_collection.find_one_and_update(
        {
            "_id": ObjectId(vehicle_id)
        },
        {
            "$set": update_data
        },
        return_document=ReturnDocument.AFTER,
    )

    if vehicle is None:
        return None

    vehicle["id"] = str(vehicle["_id"])
    vehicle.pop("_id")

    return vehicle