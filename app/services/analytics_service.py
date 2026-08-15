from app.database.mongodb import (
    user_collection,
    vehicle_collection,
    booking_collection,
)

from bson import ObjectId

async def admin_dashboard():

    total_users = await user_collection.count_documents({})

    total_vehicles = await vehicle_collection.count_documents({})

    total_bookings = await booking_collection.count_documents({})

    pending = await booking_collection.count_documents(
        {
            "status": "Pending"
        }
    )

    accepted = await booking_collection.count_documents(
        {
            "status": "Accepted"
        }
    )

    rejected = await booking_collection.count_documents(
        {
            "status": "Rejected"
        }
    )

    cancelled = await booking_collection.count_documents(
        {
            "status": "Cancelled"
        }
    )

    revenue = 0

    cursor = booking_collection.find(
        {
            "payment_status": "Paid"
        }
    )

    async for booking in cursor:
        revenue += booking["total_price"]

    return {
        "total_users": total_users,
        "total_vehicles": total_vehicles,
        "total_bookings": total_bookings,
        "pending_bookings": pending,
        "accepted_bookings": accepted,
        "rejected_bookings": rejected,
        "cancelled_bookings": cancelled,
        "total_revenue": revenue
    }

async def owner_dashboard(owner_id: str):

    total_vehicles = await vehicle_collection.count_documents(
        {
            "owner_id": owner_id
        }
    )

    pending = await booking_collection.count_documents(
        {
            "owner_id": owner_id,
            "status": "Pending"
        }
    )

    accepted = await booking_collection.count_documents(
        {
            "owner_id": owner_id,
            "status": "Accepted"
        }
    )

    cancelled = await booking_collection.count_documents(
        {
            "owner_id": owner_id,
            "status": "Cancelled"
        }
    )

    earnings = 0

    cursor = booking_collection.find(
        {
            "owner_id": owner_id,
            "payment_status": "Paid"
        }
    )

    async for booking in cursor:
        earnings += booking["total_price"]

    return {
        "total_vehicles": total_vehicles,
        "pending_bookings": pending,
        "accepted_bookings": accepted,
        "cancelled_bookings": cancelled,
        "total_earnings": earnings
    }