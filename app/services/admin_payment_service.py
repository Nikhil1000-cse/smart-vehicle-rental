from bson import ObjectId

from app.database.mongodb import payment_collection


async def get_all_admin_payments():

    payments = []

    cursor = payment_collection.find().sort(
        "paid_at",
        -1
    )

    async for payment in cursor:
        payment["id"] = str(payment["_id"])
        payments.append(payment)

    return payments


async def get_admin_payment_details(
    payment_id: str
):

    if not ObjectId.is_valid(payment_id):
        return None

    payment = await payment_collection.find_one(
        {
            "_id": ObjectId(payment_id)
        }
    )

    if payment is None:
        return None

    payment["id"] = str(payment["_id"])

    return payment


async def search_admin_payments(

    payment_status: str | None = None,
    payment_method: str | None = None

):

    query = {}

    if payment_status:
        query["payment_status"] = payment_status

    if payment_method:
        query["payment_method"] = payment_method

    payments = []

    cursor = payment_collection.find(query).sort(
        "paid_at",
        -1
    )

    async for payment in cursor:

        payment["id"] = str(payment["_id"])

        payments.append(payment)

    return payments


async def delete_payment_admin(
    payment_id: str
):

    payment = await get_admin_payment_details(
        payment_id
    )

    if payment is None:
        return None

    await payment_collection.delete_one(
        {
            "_id": ObjectId(payment_id)
        }
    )

    return True