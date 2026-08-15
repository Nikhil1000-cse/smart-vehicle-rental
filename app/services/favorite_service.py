from bson import ObjectId

from app.database.mongodb import (
    favorite_collection,
    vehicle_collection
)

from app.models.favorite_model import create_favorite_document


async def add_to_favorites(
    vehicle_id: str,
    customer_id: str
):

    vehicle = await vehicle_collection.find_one(
        {
            "_id": ObjectId(vehicle_id)
        }
    )

    if vehicle is None:
        return None

    existing = await favorite_collection.find_one(
        {
            "customer_id": customer_id,
            "vehicle_id": vehicle_id
        }
    )

    if existing:
        return "already_exists"

    document = create_favorite_document(
        customer_id,
        vehicle_id
    )

    result = await favorite_collection.insert_one(
        document
    )

    document["id"] = str(result.inserted_id)

    return document

async def get_my_favorites(customer_id: str):

    favorites = []

    cursor = favorite_collection.find(
        {
            "customer_id": customer_id
        }
    )

    async for favorite in cursor:

        vehicle = await vehicle_collection.find_one(
            {
                "_id": ObjectId(favorite["vehicle_id"])
            }
        )

        if vehicle:

            vehicle["id"] = str(vehicle["_id"])
            vehicle.pop("_id")

            favorites.append(vehicle)

    return favorites


async def remove_from_favorites(
    vehicle_id: str,
    customer_id: str
):

    favorite = await favorite_collection.find_one(
        {
            "customer_id": customer_id,
            "vehicle_id": vehicle_id
        }
    )

    if favorite is None:
        return None

    await favorite_collection.delete_one(
        {
            "_id": favorite["_id"]
        }
    )

    return True