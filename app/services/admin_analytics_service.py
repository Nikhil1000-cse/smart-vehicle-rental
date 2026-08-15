from app.database.mongodb import (
    user_collection,
    vehicle_collection,
    booking_collection,
    payment_collection,
)


async def dashboard_statistics():

    total_users = await user_collection.count_documents({})

    total_customers = await user_collection.count_documents(
        {
            "role": "customer"
        }
    )

    total_owners = await user_collection.count_documents(
        {
            "role": "owner"
        }
    )

    total_admins = await user_collection.count_documents(
        {
            "role": "admin"
        }
    )

    total_vehicles = await vehicle_collection.count_documents({})

    available_vehicles = await vehicle_collection.count_documents(
        {
            "availability": True
        }
    )

    unavailable_vehicles = await vehicle_collection.count_documents(
        {
            "availability": False
        }
    )

    total_bookings = await booking_collection.count_documents({})

    pending_bookings = await booking_collection.count_documents(
        {
            "status": "Pending"
        }
    )

    accepted_bookings = await booking_collection.count_documents(
        {
            "status": "Accepted"
        }
    )

    ongoing_bookings = await booking_collection.count_documents(
        {
            "status": "Ongoing"
        }
    )

    completed_bookings = await booking_collection.count_documents(
        {
            "status": "Completed"
        }
    )

    cancelled_bookings = await booking_collection.count_documents(
        {
            "status": "Cancelled"
        }
    )

    payments = []

    cursor = payment_collection.find(
        {
            "payment_status": "Paid"
        }
    )

    async for payment in cursor:
        payments.append(payment)

    total_revenue = sum(
        payment.get("amount", 0)
        for payment in payments
    )

    total_refund = 0

    refund_cursor = payment_collection.find(
        {
            "refund_status": "Refunded"
        }
    )

    async for payment in refund_cursor:
        total_refund += payment.get("amount", 0)

    average_booking_value = (
        total_revenue / total_bookings
        if total_bookings
        else 0
    )

    return {

        "users": {
            "total": total_users,
            "customers": total_customers,
            "owners": total_owners,
            "admins": total_admins,
        },

        "vehicles": {
            "total": total_vehicles,
            "available": available_vehicles,
            "unavailable": unavailable_vehicles,
        },

        "bookings": {
            "total": total_bookings,
            "pending": pending_bookings,
            "accepted": accepted_bookings,
            "ongoing": ongoing_bookings,
            "completed": completed_bookings,
            "cancelled": cancelled_bookings,
        },

        "payments": {
            "revenue": total_revenue,
            "refund": total_refund,
            "average_booking_value": average_booking_value,
        },
    }