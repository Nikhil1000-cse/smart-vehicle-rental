from datetime import datetime, timezone
import uuid 

from bson import ObjectId
from app.services.invoice_service import generate_invoice
from app.database.mongodb import (
    booking_collection,
    payment_collection,

)


async def pay_booking(
    booking_id: str,
    customer_id: str,
    payment_method: str
):

    booking = await booking_collection.find_one(
        {"_id": ObjectId(booking_id)}
    )

    if booking is None:
        return None

    if booking["customer_id"] != customer_id:
        return "forbidden"
    
    if booking["status"] != "Accepted":
        return "booking_not_accepted"

    existing_payment = await payment_collection.find_one(
        {
            "booking_id": booking_id,
            "payment_status": "Paid"
        }
    )

    if existing_payment:
        return "already_paid"
    
    amount = booking.get("total_price", 0)

    if amount <= 0:
        return "invalid_amount"

    transaction_id = f"TXN-{uuid.uuid4().hex[:10].upper()}"

    payment = {
    "booking_id": booking_id,
    "customer_id": customer_id,
    "amount": booking["total_price"],
    "transaction_id": transaction_id,
    "payment_method": payment_method,
    "payment_status": "Paid",
    "refund_status": "Not Refunded",
    "paid_at": datetime.utcnow(),
    "refunded_at": None,
}

    result = await payment_collection.insert_one(payment)

    await booking_collection.update_one(
    {"_id": ObjectId(booking_id)},
    {
        "$set": {
            "payment_status": "Paid"
        }
    }
)
    payment["_id"] = result.inserted_id
    payment["id"] = str(payment["_id"])

    invoice_path = await generate_invoice(booking_id)

    if invoice_path:
      payment["invoice_path"] = invoice_path
    else:
      payment["invoice_path"] = None

    return payment

async def get_my_payments(customer_id: str):

    payments = []

    cursor = payment_collection.find(
    {
        "customer_id": customer_id
    }
    ).sort(
      "paid_at",
         -1         
)

    async for payment in cursor:
        payment["id"] = str(payment["_id"])
        payments.append(payment)

    return payments

async def get_owner_payments(owner_id: str):

    owner_bookings = []

    # Get all bookings belonging to this owner
    booking_cursor = booking_collection.find(
        {
            "owner_id": owner_id
        }
    )

    async for booking in booking_cursor:
        owner_bookings.append(str(booking["_id"]))

    # Owner has no bookings
    if not owner_bookings:
        return []

    payments = []

    # Get payments belonging to those bookings
    payment_cursor = payment_collection.find(
        {
            "booking_id": {
                "$in": owner_bookings
            }
        }
    ).sort(
        "paid_at",
        -1
    )

    async for payment in payment_cursor:

        payment["id"] = str(payment["_id"])

        payments.append(payment)

    return payments

async def get_payment_details(
    payment_id: str,
    customer_id: str
):

    payment = await payment_collection.find_one(
        {"_id": ObjectId(payment_id)}
    )

    if payment is None:
        return None

    if payment["customer_id"] != customer_id:
        return "forbidden"

    payment["id"] = str(payment["_id"])

    return payment

async def get_all_payments():

    payments = []

    cursor = payment_collection.find().sort(
        "paid_at",
        -1
    )

    async for payment in cursor:

        payment["id"] = str(payment["_id"])

        payments.append(payment)

    return payments

async def refund_payment(
    payment_id: str,
    customer_id: str
):

    payment = await payment_collection.find_one(
        {
            "_id": ObjectId(payment_id)
        }
    )

    if payment is None:
        return None

    if payment["customer_id"] != customer_id:
        return "forbidden"

    if payment["refund_status"] == "Refunded":
        return "already_refunded"

    await payment_collection.update_one(
        {
            "_id": ObjectId(payment_id)
        },
        {
            "$set": {
                "refund_status": "Refunded",
                "payment_status": "Refunded",
                "refunded_at": datetime.utcnow()
            }
        }
    )

    payment["refund_status"] = "Refunded"
    payment["payment_status"] = "Refunded"
    payment["refunded_at"] = datetime.utcnow()

    return payment

async def approve_refund(
    payment_id: str
):

    payment = await payment_collection.find_one(
        {
            "_id": ObjectId(payment_id)
        }
    )

    if payment is None:
        return None

    if payment["refund_status"] != "Pending Approval":
        return "invalid_status"

    await payment_collection.update_one(
        {
            "_id": payment["_id"]
        },
        {
            "$set": {
                "payment_status": "Refunded",
                "refund_status": "Refunded",
                "refunded_at": datetime.now(timezone.utc)
            }
        }
    )

    payment["payment_status"] = "Refunded"
    payment["refund_status"] = "Refunded"
    payment["refunded_at"] = datetime.now(timezone.utc)

    return payment