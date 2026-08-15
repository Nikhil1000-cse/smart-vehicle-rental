from datetime import datetime
from bson import ObjectId
from app.database.mongodb import coupon_collection
from app.models.coupon_model import create_coupon_document


async def create_coupon(coupon):

    coupon_data = coupon.model_dump()

    existing_coupon = await coupon_collection.find_one(
        {
            "code": coupon_data["code"].upper()
        }
    )

    if existing_coupon:
        return "already_exists"

    if coupon_data["expiry_date"] <= datetime.utcnow():
        return "expired"

    document = create_coupon_document(coupon_data)
    result = await coupon_collection.insert_one(document)
    document["id"] = str(result.inserted_id)

    return document


async def get_all_coupons():

    coupons = []

    cursor = coupon_collection.find()

    async for coupon in cursor:

        coupon["id"] = str(coupon["_id"])
        coupon.pop("_id")

        coupons.append(coupon)

    return coupons


async def get_coupon_by_code(code: str):

    coupon = await coupon_collection.find_one(
        {
            "code": code.upper()
        }
    )

    if coupon is None:
        return None

    coupon["id"] = str(coupon["_id"])
    coupon.pop("_id")

    return coupon

async def update_coupon(coupon_id: str, coupon_data):

    update_data = coupon_data.model_dump(exclude_unset=True)

    coupon = await coupon_collection.find_one(
        {"_id": ObjectId(coupon_id)}
    )

    if coupon is None:
        return None

    updated_coupon = await coupon_collection.find_one_and_update(
        {"_id": ObjectId(coupon_id)},
        {"$set": update_data},
        return_document=True
    )

    updated_coupon["id"] = str(updated_coupon["_id"])
    updated_coupon.pop("_id")

    return updated_coupon

async def delete_coupon(coupon_id: str):

    coupon = await coupon_collection.find_one(
        {"_id": ObjectId(coupon_id)}
    )

    if coupon is None:
        return None

    await coupon_collection.delete_one(
        {"_id": ObjectId(coupon_id)}
    )

    return True