from bson import ObjectId

from app.database.mongodb import booking_collection

async def get_vehicle_availability(vehicle_id: str):

    bookings = []

    cursor = booking_collection.find(
        {
            "vehicle_id": vehicle_id,
            "status": {
                "$in": [
                    "Pending",
                    "Accepted",
                    "paid"
                ]
            }
        }
    )

    async for booking in cursor:

        booking["id"] = str(booking["_id"])

        bookings.append({
            "start_date": booking["start_date"],
            "end_date": booking["end_date"],
            "status": booking["status"]
        })

    return bookings