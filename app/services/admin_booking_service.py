from bson import ObjectId
from app.database.mongodb import booking_collection


async def get_all_bookings():

    bookings = []

    cursor = booking_collection.find().sort("created_at", -1)

    async for booking in cursor:
        booking["id"] = str(booking["_id"])
        bookings.append(booking)

    return bookings


async def get_booking_details(booking_id: str):

    if not ObjectId.is_valid(booking_id):
        return None

    booking = await booking_collection.find_one(
        {
            "_id": ObjectId(booking_id)
        }
    )

    if booking is None:
        return None

    booking["id"] = str(booking["_id"])

    return booking


async def update_booking_status_admin(
    booking_id: str,
    status: str
):

    booking = await get_booking_details(booking_id)

    if booking is None:
        return None

    await booking_collection.update_one(
        {
            "_id": ObjectId(booking_id)
        },
        {
            "$set": {
                "status": status
            }
        }
    )

    booking["status"] = status

    return booking


async def delete_booking_admin(
    booking_id: str
):

    booking = await get_booking_details(booking_id)

    if booking is None:
        return None

    await booking_collection.delete_one(
        {
            "_id": ObjectId(booking_id)
        }
    )

    return True


async def search_bookings(
    status: str | None = None,
    payment_status: str | None = None
):

    query = {}

    if status:
        query["status"] = status

    if payment_status:
        query["payment_status"] = payment_status

    bookings = []

    cursor = booking_collection.find(query).sort(
        "created_at",
        -1
    )

    async for booking in cursor:
        booking["id"] = str(booking["_id"])
        bookings.append(booking)

    return bookings