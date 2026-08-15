from bson import ObjectId

from app.database.mongodb import (
    db,
    booking_collection,
    payment_collection,
    review_collection,
    vehicle_collection,
)

user_collection = db.users


async def get_all_users(
    search: str = "",
    role: str = "",
    status: str = "",
    page: int = 1,
    limit: int = 10,
):

    query = {}

    if search:
        query["$or"] = [
            {
                "full_name": {
                    "$regex": search,
                    "$options": "i",
                }
            },
            {
                "email": {
                    "$regex": search,
                    "$options": "i",
                }
            },
        ]

    if role:
        query["role"] = role

    if status == "active":
        query["is_active"] = True

    elif status == "inactive":
        query["is_active"] = False

    total = await user_collection.count_documents(query)

    skip = (page - 1) * limit

    users = []

    cursor = (
        user_collection.find(query)
        .skip(skip)
        .limit(limit)
    )

    async for user in cursor:

        user["id"] = str(user["_id"])

        user.pop("_id", None)
        user.pop("password", None)

        users.append(user)

    return {
        "users": users,
        "total": total,
        "page": page,
        "limit": limit,
        "total_pages": (total + limit - 1) // limit,
    }


async def get_user(user_id: str):

    user = await user_collection.find_one(
        {"_id": ObjectId(user_id)}
    )

    print("=" * 60)
    print("USER DOCUMENT")
    print(user)
    print("=" * 60) 

    if not user:
        return None

    user["id"] = str(user["_id"])

    user.pop("_id", None)
    user.pop("password", None)

    user.setdefault("phone", "")
    user.setdefault("gender", "")
    user.setdefault("dob", "")
    user.setdefault("address", "")
    user.setdefault("created_at", "")
    user.setdefault("last_login", "")

    role = str(user.get("role", "")).strip().lower()

    print("=" * 60)
    print("USER :", user["full_name"])
    print("ROLE :", role)
    print("USER ID :", user["id"])
    print("=" * 60)

    # ===========================================================
    # CUSTOMER
    # ===========================================================

    if role == "customer":

        total_bookings = await booking_collection.count_documents(
            {
                "customer_id": user["id"]
            }
        )

        print("Customer ID:", user["id"])
        print("Total Bookings:", total_bookings)

        completed_trips = await booking_collection.count_documents(
            {
                "customer_id": user["id"],
                "status": "Completed"
            }
        )
        print("Completed Trips:", completed_trips)

        # change this field if your review schema is different
        total_reviews = await review_collection.count_documents(
    {
        "customer_id": user["id"]
    }
    )

        payments = payment_collection.find(
            {
                "customer_id": user["id"],
                "payment_status": "Paid"
            }
        )

        total_payments = 0

        async for payment in payments:
            print("PAYMENT :", payment)
            total_payments += payment.get("amount", 0)

        print("Bookings :", total_bookings)
        print("Completed :", completed_trips)
        print("Reviews :", total_reviews)
        print("Payments :", total_payments)

        user["total_bookings"] = total_bookings
        user["completed_trips"] = completed_trips
        user["total_reviews"] = total_reviews
        user["total_payments"] = total_payments

    # ===========================================================
    # OWNER
    # ===========================================================

    elif role == "owner":

        total_vehicles = await vehicle_collection.count_documents(
            {
                "owner_id": user["id"]
            }
        )

        total_bookings = await booking_collection.count_documents(
            {
                "owner_id": user["id"]
            }
        )

        completed_trips = await booking_collection.count_documents(
            {
                "owner_id": user["id"],
                "status": "Completed"
            }
        )

        revenue = 0

        payments = payment_collection.find(
            {
                "payment_status": "Paid"
            }
        )

        async for payment in payments:

            booking_id = payment.get("booking_id")

            if not booking_id:
                continue

            booking = await booking_collection.find_one(
                {
                    "_id": ObjectId(booking_id)
                }
            )

            if booking and booking.get("owner_id") == user["id"]:
                revenue += payment.get("amount", 0)

        print("Vehicles :", total_vehicles)
        print("Bookings :", total_bookings)
        print("Completed :", completed_trips)
        print("Revenue :", revenue)

        user["total_vehicles"] = total_vehicles
        user["total_bookings"] = total_bookings
        user["completed_trips"] = completed_trips
        user["total_reviews"] = 0
        user["total_payments"] = revenue

    # ===========================================================
    # ADMIN
    # ===========================================================

    else:

        total_bookings = await booking_collection.count_documents({})

        completed_trips = await booking_collection.count_documents(
            {
                "status": "Completed"
            }
        )

        total_reviews = await review_collection.count_documents({})

        revenue = 0

        cursor = payment_collection.find(
            {
                "payment_status": "Paid"
            }
        )

        async for payment in cursor:
            revenue += payment.get("amount", 0)

        print("Bookings :", total_bookings)
        print("Completed :", completed_trips)
        print("Reviews :", total_reviews)
        print("Revenue :", revenue)

        user["total_bookings"] = total_bookings
        user["completed_trips"] = completed_trips
        user["total_reviews"] = total_reviews
        user["total_payments"] = revenue

    print("=" * 70 + "\n")

    return user


async def change_status(user_id):

    user = await user_collection.find_one(
        {"_id": ObjectId(user_id)}
    )

    if not user:
        return None

    new_status = not user["is_active"]

    await user_collection.update_one(
        {"_id": ObjectId(user_id)},
        {
            "$set": {
                "is_active": new_status
            }
        }
    )

    return new_status


async def delete_user(user_id):

    result = await user_collection.delete_one(
        {
            "_id": ObjectId(user_id)
        }
    )

    return result.deleted_count > 0