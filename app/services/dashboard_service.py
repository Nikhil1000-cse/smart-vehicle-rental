from bson import ObjectId

from app.database.mongodb import (
    booking_collection,
    vehicle_collection,
    user_collection,
    payment_collection,
    review_collection,
    favorite_collection,
    coupon_collection,
    maintenance_collection,
)



async def customer_dashboard(customer_id: str):

    total_bookings = await booking_collection.count_documents(
        {
            "customer_id": customer_id
        }
    )

    pending_bookings = await booking_collection.count_documents(
        {
            "customer_id": customer_id,
            "status": "Pending"
        }
    )

    accepted_bookings = await booking_collection.count_documents(
        {
            "customer_id": customer_id,
            "status": "Accepted"
        }
    )

    completed_bookings = await booking_collection.count_documents(
        {
            "customer_id": customer_id,
            "status": "Completed"
        }
    )

    cancelled_bookings = await booking_collection.count_documents(
        {
            "customer_id": customer_id,
            "status": "Cancelled"
        }
    )

    favourite_vehicles = await favorite_collection.count_documents(
        {
            "customer_id": customer_id
        }
    )

    total_reviews = await review_collection.count_documents(
        {
            "customer_id": customer_id
        }
    )

    total_payments = await payment_collection.count_documents(
        {
            "customer_id": customer_id,
            "payment_status": "Paid"
        }
    )

    total_spent = 0

    cursor = payment_collection.find(
        {
            "customer_id": customer_id,
            "payment_status": "Paid"
        }
    )

    async for payment in cursor:
        total_spent += payment.get("amount", 0)

    upcoming_bookings = await booking_collection.count_documents(
        {
            "customer_id": customer_id,
            "status": {
                "$in": [
                    "Pending",
                    "Accepted"
                ]
            }
        }
    )

    return {

        "bookings": {
            "total": total_bookings,
            "pending": pending_bookings,
            "accepted": accepted_bookings,
            "completed": completed_bookings,
            "cancelled": cancelled_bookings,
            "upcoming": upcoming_bookings
        },

        "payments": {
            "total_transactions": total_payments,
            "total_spent": total_spent
        },

        "activity": {
            "favorite_vehicles": favourite_vehicles,
            "reviews_given": total_reviews
        }
    }


async def owner_dashboard(owner_id: str):


    total_vehicles = await vehicle_collection.count_documents(
        {
            "owner_id": owner_id
        }
    )

    available_vehicles = await vehicle_collection.count_documents(
        {
            "owner_id": owner_id,
            "availability": True
        }
    )

    unavailable_vehicles = await vehicle_collection.count_documents(
        {
            "owner_id": owner_id,
            "availability": False
        }
    )

    maintenance_vehicles = await maintenance_collection.count_documents(
        {
            "owner_id": owner_id,
            "completed": False
        }
    )

    total_bookings = await booking_collection.count_documents(
        {
            "owner_id": owner_id
        }
    )

    pending_bookings = await booking_collection.count_documents(
        {
            "owner_id": owner_id,
            "status": "Pending"
        }
    )

    accepted_bookings = await booking_collection.count_documents(
        {
            "owner_id": owner_id,
            "status": "Accepted"
        }
    )

    completed_bookings = await booking_collection.count_documents(
        {
            "owner_id": owner_id,
            "status": "Completed"
        }
    )

    cancelled_bookings = await booking_collection.count_documents(
        {
            "owner_id": owner_id,
            "status": "Cancelled"
        }
    )

  
    revenue = 0

    payment_cursor = payment_collection.find()

    async for payment in payment_cursor:

        if payment.get("payment_status") != "Paid":
            continue

        booking = await booking_collection.find_one(
            {
                "_id": ObjectId(payment["booking_id"])
            }
        )

        if booking and booking["owner_id"] == owner_id:
            revenue += payment.get("amount", 0)

    vehicle_cursor = vehicle_collection.find(
        {
            "owner_id": owner_id
        }
    )

    total_reviews = 0
    total_rating = 0
    rated_vehicles = 0

    async for vehicle in vehicle_cursor:

        reviews = vehicle.get("total_reviews", 0)
        rating = vehicle.get("average_rating", 0)

        total_reviews += reviews

        if reviews > 0:
            total_rating += rating
            rated_vehicles += 1

    average_rating = (
        round(total_rating / rated_vehicles, 2)
        if rated_vehicles > 0
        else 0
    )

    return {

        "vehicles": {

            "total": total_vehicles,
            "available": available_vehicles,
            "unavailable": unavailable_vehicles,
            "under_maintenance": maintenance_vehicles
        },

        "bookings": {

            "total": total_bookings,
            "pending": pending_bookings,
            "accepted": accepted_bookings,
            "completed": completed_bookings,
            "cancelled": cancelled_bookings
        },

        "earnings": {

            "total_revenue": revenue
        },

        "ratings": {

            "average_rating": average_rating,
            "total_reviews": total_reviews
        }
    }



async def admin_dashboard():


    total_users = await user_collection.count_documents({})

    total_customers = await user_collection.count_documents(
        {"role": "customer"}
    )

    total_owners = await user_collection.count_documents(
        {"role": "owner"}
    )

    total_admins = await user_collection.count_documents(
        {"role": "admin"}
    )

    active_users = await user_collection.count_documents(
        {"is_active": True}
    )

    inactive_users = await user_collection.count_documents(
        {"is_active": False}
    )


    total_vehicles = await vehicle_collection.count_documents({})

    available_vehicles = await vehicle_collection.count_documents(
        {"availability": True}
    )

    unavailable_vehicles = await vehicle_collection.count_documents(
        {"availability": False}
    )

    maintenance_vehicles = await maintenance_collection.count_documents(
        {"completed": False}
    )


    total_bookings = await booking_collection.count_documents({})

    pending_bookings = await booking_collection.count_documents(
        {"status": "Pending"}
    )

    accepted_bookings = await booking_collection.count_documents(
        {"status": "Accepted"}
    )

    completed_bookings = await booking_collection.count_documents(
        {"status": "Completed"}
    )

    cancelled_bookings = await booking_collection.count_documents(
        {"status": "Cancelled"}
    )


    total_payments = await payment_collection.count_documents({})

    paid_payments = await payment_collection.count_documents(
        {"payment_status": "Paid"}
    )

    refunded_payments = await payment_collection.count_documents(
        {"payment_status": "Refunded"}
    )

    pending_refunds = await payment_collection.count_documents(
        {"refund_status": "Pending Approval"}
    )

    total_revenue = 0

    payment_cursor = payment_collection.find(
        {
            "payment_status": "Paid"
        }
    )

    async for payment in payment_cursor:
        total_revenue += payment.get("amount", 0)


    total_reviews = await review_collection.count_documents({})

    total_rating = 0

    review_cursor = review_collection.find()

    async for review in review_cursor:
        total_rating += review.get("rating", 0)

    average_rating = (
        round(total_rating / total_reviews, 2)
        if total_reviews > 0
        else 0
    )


    total_coupons = await coupon_collection.count_documents({})

    active_coupons = await coupon_collection.count_documents(
        {
            "is_active": True
        }
    )

    inactive_coupons = await coupon_collection.count_documents(
        {
            "is_active": False
        }
    )


    total_favorites = await favorite_collection.count_documents({})

    total_maintenance = await maintenance_collection.count_documents({})

    completed_maintenance = await maintenance_collection.count_documents(
        {
            "completed": True
        }
    )

    pending_maintenance = await maintenance_collection.count_documents(
        {
            "completed": False
        }
    )

    top_vehicle = await vehicle_collection.find_one(
        sort=[("average_rating", -1)]
    )

    if top_vehicle:

        top_vehicle_data = {
            "vehicle_id": str(top_vehicle["_id"]),
            "brand": top_vehicle["brand"],
            "model": top_vehicle["model"],
            "average_rating": top_vehicle.get("average_rating", 0),
            "total_reviews": top_vehicle.get("total_reviews", 0)
        }

    else:

        top_vehicle_data = None

 
    return {

        "users": {

            "total": total_users,
            "customers": total_customers,
            "owners": total_owners,
            "admins": total_admins,
            "active": active_users,
            "inactive": inactive_users
        },

        "vehicles": {

            "total": total_vehicles,
            "available": available_vehicles,
            "unavailable": unavailable_vehicles,
            "under_maintenance": maintenance_vehicles
        },

        "bookings": {

            "total": total_bookings,
            "pending": pending_bookings,
            "accepted": accepted_bookings,
            "completed": completed_bookings,
            "cancelled": cancelled_bookings
        },

        "payments": {

            "total": total_payments,
            "paid": paid_payments,
            "refunded": refunded_payments,
            "pending_refunds": pending_refunds,
            "total_revenue": total_revenue
        },

        "reviews": {

            "total_reviews": total_reviews,
            "average_rating": average_rating
        },

        "coupons": {

            "total": total_coupons,
            "active": active_coupons,
            "inactive": inactive_coupons
        },

        "maintenance": {

            "total": total_maintenance,
            "completed": completed_maintenance,
            "pending": pending_maintenance
        },

        "favorites": {

            "total": total_favorites
        },

        "top_rated_vehicle": top_vehicle_data
    }