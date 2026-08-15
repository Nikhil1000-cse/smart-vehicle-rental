from datetime import datetime

from bson import ObjectId

from app.database.mongodb import (
    booking_collection,
    review_collection,
    vehicle_collection
)

async def update_vehicle_rating(vehicle_id: str):

    cursor = review_collection.find(
        {"vehicle_id": vehicle_id}
    )

    reviews = []
    total_rating = 0

    async for review in cursor:
        reviews.append(review)
        total_rating += review["rating"]

    total_reviews = len(reviews)

    average_rating = (
        total_rating / total_reviews
        if total_reviews > 0
        else 0
    )

    await vehicle_collection.update_one(
        {
            "_id": ObjectId(vehicle_id)
        },
        {
            "$set": {
                "average_rating": round(average_rating, 2),
                "total_reviews": total_reviews
            }
        }
    )

async def add_review(
    data,
    customer_id: str
):
    if not ObjectId.is_valid(data.booking_id):
        return None

    booking = await booking_collection.find_one(
        {"_id": ObjectId(data.booking_id)}
    )

    if booking is None:
        return None

    if booking["customer_id"] != customer_id:
        return "forbidden"

    # Customer can review only after completing the trip
    if booking.get("status") != "Completed":
        return "booking_not_completed"

    if booking["vehicle_id"] != data.vehicle_id:
        return "wrong_vehicle"

    existing_review = await review_collection.find_one(
        {
            "booking_id": data.booking_id
        }
    )

    if existing_review:
        return "already_reviewed"

    review = {
        "booking_id": data.booking_id,
        "vehicle_id": data.vehicle_id,
        "customer_id": customer_id,
        "rating": data.rating,
        "review": data.review,
        "created_at": datetime.utcnow()
    }

    result = await review_collection.insert_one(review)

    review["_id"] = result.inserted_id
    review["id"] = str(review["_id"])

    await update_vehicle_rating(
       data.vehicle_id
)

    return review

async def get_vehicle_reviews(vehicle_id: str):

    reviews = []

    cursor = review_collection.find(
        {"vehicle_id": vehicle_id}
    )

    total_rating = 0

    async for review in cursor:

        review["id"] = str(review["_id"])

        total_rating += review["rating"]

        reviews.append(review)

    total_reviews = len(reviews)

    average_rating = (
        total_rating / total_reviews
        if total_reviews > 0
        else 0
    )

    return {
        "average_rating": round(average_rating, 2),
        "total_reviews": total_reviews,
        "reviews": reviews
    }

async def get_my_reviews(customer_id: str):

    reviews = []

    cursor = review_collection.find(
        {"customer_id": customer_id}
    )

    async for review in cursor:
        review["id"] = str(review["_id"])
        reviews.append(review)

    return reviews

async def update_review(
    review_id: str,
    data,
    customer_id: str
):
    if not ObjectId.is_valid(review_id):
        return None

    review = await review_collection.find_one(
        {"_id": ObjectId(review_id)}
    )

    if review is None:
        return None

    if review["customer_id"] != customer_id:
        return "forbidden"

    await review_collection.update_one(
        {"_id": ObjectId(review_id)},
        {
            "$set": {
                "rating": data.rating,
                "review": data.review
            }
        }
    )

    updated_review = await review_collection.find_one(
        {"_id": ObjectId(review_id)}
    )

    updated_review["id"] = str(updated_review["_id"])

    await update_vehicle_rating(
       updated_review["vehicle_id"]
)

    return updated_review

async def delete_review(
    review_id: str,
    customer_id: str
):
    if not ObjectId.is_valid(review_id):
        return None
    
    review = await review_collection.find_one(
        {"_id": ObjectId(review_id)}
    )

    if review is None:
        return None

    if review["customer_id"] != customer_id:
        return "forbidden"

    vehicle_id = review["vehicle_id"]

    await review_collection.delete_one(
      {"_id": ObjectId(review_id)}
)

    await update_vehicle_rating(vehicle_id)

    return "deleted"