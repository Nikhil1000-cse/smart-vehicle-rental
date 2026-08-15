from datetime import datetime

from bson import ObjectId

from app.database.mongodb import (
    maintenance_collection,
    vehicle_collection
)


async def create_maintenance(data, owner_id: str):

    vehicle = await vehicle_collection.find_one(
        {
            "_id": ObjectId(data.vehicle_id)
        }
    )

    if vehicle is None:
        return None

    if vehicle["owner_id"] != owner_id:
        return "forbidden"

    maintenance = {
        "vehicle_id": data.vehicle_id,
        "owner_id": owner_id,
        "title": data.title,
        "description": data.description,
        "maintenance_date": data.maintenance_date.isoformat(),
        "estimated_cost": data.estimated_cost,
        "completed": False,
        "created_at": datetime.utcnow()
    }

    result = await maintenance_collection.insert_one(
        maintenance
    )

    await vehicle_collection.update_one(
        {
            "_id": ObjectId(data.vehicle_id)
        },
        {
            "$set": {
                "availability": False
            }
        }
    )

    maintenance["_id"] = result.inserted_id
    maintenance["id"] = str(result.inserted_id)
    maintenance.pop("_id", None)

    return maintenance


async def get_my_maintenance(owner_id: str):

    maintenances = []

    cursor = maintenance_collection.find(
        {
            "owner_id": owner_id
        }
    )

    async for item in cursor:

        item["id"] = str(item["_id"])
        item.pop("_id", None)

        maintenances.append(item)

    return maintenances


async def get_vehicle_maintenance(vehicle_id: str):

    maintenances = []

    cursor = maintenance_collection.find(
        {
            "vehicle_id": vehicle_id
        }
    )

    async for item in cursor:

        item["id"] = str(item["_id"])
        item.pop("_id", None)

        maintenances.append(item)

    return maintenances


async def update_maintenance(
    maintenance_id: str,
    data,
    owner_id: str
):

    maintenance = await maintenance_collection.find_one(
        {
            "_id": ObjectId(maintenance_id)
        }
    )

    if maintenance is None:
        return None

    if maintenance["owner_id"] != owner_id:
        return "forbidden"

    update_data = {
        k: v
        for k, v in data.model_dump().items()
        if v is not None
    }

    if update_data:

        if "maintenance_date" in update_data:
            update_data["maintenance_date"] = (
                update_data["maintenance_date"].isoformat()
            )

        await maintenance_collection.update_one(
            {
                "_id": ObjectId(maintenance_id)
            },
            {
                "$set": update_data
            }
        )

    updated = await maintenance_collection.find_one(
        {
            "_id": ObjectId(maintenance_id)
        }
    )

    updated["id"] = str(updated["_id"])
    updated.pop("_id", None)

    return updated


async def complete_maintenance(
    maintenance_id: str,
    owner_id: str
):

    maintenance = await maintenance_collection.find_one(
        {
            "_id": ObjectId(maintenance_id)
        }
    )

    if maintenance is None:
        return None

    if maintenance["owner_id"] != owner_id:
        return "forbidden"

    await maintenance_collection.update_one(
        {
            "_id": ObjectId(maintenance_id)
        },
        {
            "$set": {
                "completed": True
            }
        }
    )

    await vehicle_collection.update_one(
        {
            "_id": ObjectId(
                maintenance["vehicle_id"]
            )
        },
        {
            "$set": {
                "availability": True
            }
        }
    )

    return "completed"


async def delete_maintenance(
    maintenance_id: str,
    owner_id: str
):

    maintenance = await maintenance_collection.find_one(
        {
            "_id": ObjectId(maintenance_id)
        }
    )

    if maintenance is None:
        return None

    if maintenance["owner_id"] != owner_id:
        return "forbidden"

    await maintenance_collection.delete_one(
        {
            "_id": ObjectId(maintenance_id)
        }
    )

    return "deleted"