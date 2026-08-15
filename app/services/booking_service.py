from datetime import datetime, timezone

from bson import ObjectId

from app.database.mongodb import(
    booking_collection,
    vehicle_collection,
    coupon_collection,
    user_collection,
    payment_collection,
    document_collection,
)
from app.services.notification_service import create_notification


async def book_vehicle(data, customer_id):

    vehicle = await vehicle_collection.find_one(
        {"_id": ObjectId(data.vehicle_id)}
    )

    if vehicle is None:
       return None

    if not vehicle.get("availability", True):
       return "unavailable"

    if vehicle["owner_id"] == customer_id:
       return "own_vehicle"
    
    today = datetime.utcnow().date()

    if data.start_date < today:
        return "past_date"

    days = (data.end_date - data.start_date).days

    if days <= 0:
      return "invalid_dates"
    existing_booking = await booking_collection.find_one(
    {
        "vehicle_id": data.vehicle_id,
        "status": {
            "$in": ["Pending", "Accepted"]
        },
        "start_date": {
            "$lte": data.end_date.isoformat()
        },
        "end_date": {
            "$gte": data.start_date.isoformat()
        }
    }
)

    if existing_booking:
       return "already_booked"

    total_price = days * vehicle["rental_price"]

    if data.coupon_code:

      coupon = await coupon_collection.find_one(
          {
            "code": data.coupon_code.upper(),
            "is_active": True
          }
        )

      if coupon is None:
           return "invalid_coupon"

      if coupon["expiry_date"] <= datetime.utcnow():
        return "coupon_expired"

      if coupon["used_count"] >= coupon["usage_limit"]:
        return "coupon_limit_reached"

      if total_price < coupon["minimum_booking_amount"]:
        return "minimum_amount_not_met"

      if coupon["discount_type"] == "percentage":

        discount = total_price * (
            coupon["discount_value"] / 100
        )

        discount = min(
            discount,
            coupon["max_discount"]
        )

      else:

        discount = coupon["discount_value"]

      total_price -= discount

      await coupon_collection.update_one(
        {
            "_id": coupon["_id"]
        },
        {
            "$inc": {
                "used_count": 1
            }
        }
        )

    document = await document_collection.find_one(
    {
        "user_id": customer_id
    }
        )

    if not document:
        return "documents_required"

    booking = {
    "vehicle_id": data.vehicle_id,
    "customer_id": customer_id,
    "owner_id": vehicle["owner_id"],
    "start_date": data.start_date.isoformat(),
    "end_date": data.end_date.isoformat(),
    "total_price": total_price,
    "coupon_code": data.coupon_code,

    "status": "Pending",
    "payment_status": "Pending",

    "refund_amount": 0,
    "refund_status": "Not Applicable",

    "cancellation_reason": None,
    "cancelled_by": None,
    "cancelled_at": None,

    "created_at": datetime.utcnow()
}

    result = await booking_collection.insert_one(booking)

    await create_notification(
    user_id=vehicle["owner_id"],
    title="New Booking Request",
    message="A customer has requested to book your vehicle.",
    notification_type="booking",
)
    booking["_id"] = result.inserted_id
    booking["id"] = str(booking["_id"])

    customer = await user_collection.find_one(
    {
        "_id": ObjectId(customer_id)
    }
)
    
    return booking
        


async def get_my_bookings(customer_id: str):

    bookings = []

    cursor = booking_collection.find(
        {"customer_id": customer_id}
    )

    async for booking in cursor:
        booking["id"] = str(booking["_id"])
        bookings.append(booking)

    return bookings

async def get_owner_bookings(owner_id: str):

    bookings = []

    cursor = booking_collection.find(
        {"owner_id": owner_id}
    )

    async for booking in cursor:
        booking["id"] = str(booking["_id"])
        bookings.append(booking)

    return bookings

async def update_booking_status(
    booking_id: str,
    owner_id: str,
    status: str
):
    booking = await booking_collection.find_one(
        {"_id": ObjectId(booking_id)}
    )

    if booking is None:
        return None

    if booking["owner_id"] != owner_id:
        return "forbidden"

    await booking_collection.update_one(
        {"_id": ObjectId(booking_id)},
        {
            "$set": {
                "status": status
            }
        }
    )

    booking["status"] = status
    booking["id"] = str(booking["_id"])

    return booking


async def cancel_booking(
    booking_id: str,
    customer_id: str,
    reason: str | None = None
):
    # =========================================================
    # 1. VALIDATE BOOKING ID
    # =========================================================

    if not ObjectId.is_valid(booking_id):
        return "invalid_booking_id"

    booking_object_id = ObjectId(booking_id)

    # =========================================================
    # 2. FIND BOOKING
    # =========================================================

    booking = await booking_collection.find_one(
        {
            "_id": booking_object_id
        }
    )

    if booking is None:
        return None

    # =========================================================
    # 3. VERIFY CUSTOMER OWNERSHIP
    # =========================================================

    if str(booking.get("customer_id")) != str(customer_id):
        return "forbidden"

    # =========================================================
    # 4. CHECK CURRENT BOOKING STATUS
    # =========================================================

    current_status = booking.get("status")

    if current_status == "Cancelled":
        return "already_cancelled"

    # Customer can cancel only Pending or Accepted bookings.
    if current_status not in ["Pending", "Accepted"]:
        return "cannot_cancel"

    # =========================================================
    # 5. GET PAYMENT STATUS
    # =========================================================

    payment_status = booking.get(
        "payment_status",
        "Pending"
    )

    # =========================================================
    # 6. CALCULATE REFUND
    # =========================================================

    refund_amount = 0
    refund_status = "Not Applicable"

    if payment_status == "Paid":

        start_date_string = booking.get("start_date")

        if start_date_string:

            try:

                # Booking dates are stored as YYYY-MM-DD.
                # Treat the start date as UTC midnight.
                start_date = datetime.fromisoformat(
                    start_date_string
                ).replace(
                    tzinfo=timezone.utc
                )

            except (ValueError, TypeError):

                return "invalid_start_date"

            current_time = datetime.now(timezone.utc)

            hours_left = (
                start_date - current_time
            ).total_seconds() / 3600

            # -------------------------------------------------
            # 48 HOURS OR MORE
            # -------------------------------------------------

            if hours_left >= 48:

                refund_amount = float(
                    booking.get("total_price", 0)
                )

            # -------------------------------------------------
            # 24 TO 48 HOURS
            # -------------------------------------------------

            elif hours_left >= 24:

                refund_amount = round(
                    float(
                        booking.get("total_price", 0)
                    ) * 0.50,
                    2
                )

            # -------------------------------------------------
            # LESS THAN 24 HOURS
            # -------------------------------------------------

            else:

                refund_amount = 0

            refund_status = "Pending"

    # =========================================================
    # 7. UPDATE BOOKING
    # =========================================================

    cancellation_time = datetime.now(timezone.utc)

    update_data = {
        "status": "Cancelled",
        "refund_amount": refund_amount,
        "refund_status": refund_status,
        "cancellation_reason": reason,
        "cancelled_by": "Customer",
        "cancelled_at": cancellation_time,
    }

    update_result = await booking_collection.update_one(
        {
            "_id": booking_object_id
        },
        {
            "$set": update_data
        }
    )

    if update_result.modified_count == 0:
        return None

    # =========================================================
    # 8. UPDATE PAYMENT RECORD
    # =========================================================

    if payment_status == "Paid":

        payment = await payment_collection.find_one(
            {
                "booking_id": booking_id,
                "payment_status": "Paid"
            }
        )

        if payment:

            await payment_collection.update_one(
                {
                    "_id": payment["_id"]
                },
                {
                    "$set": {
                        "refund_status": "Pending Approval"
                    }
                }
            )

    # =========================================================
    # 9. NOTIFY OWNER
    # =========================================================

    owner_id = booking.get("owner_id")

    if owner_id:

        await create_notification(
            user_id=owner_id,
            title="Booking Cancelled",
            message=(
                "A customer has cancelled their booking."
            ),
            notification_type="booking",
        )

    # =========================================================
    # 10. FETCH UPDATED BOOKING
    # =========================================================

    updated_booking = await booking_collection.find_one(
        {
            "_id": booking_object_id
        }
    )

    if updated_booking is None:
        return None

    # =========================================================
    # 11. CONVERT OBJECT ID TO STRING
    # =========================================================

    updated_booking["id"] = str(
        updated_booking["_id"]
    )

    # =========================================================
    # 12. RETURN UPDATED BOOKING
    # =========================================================

    return updated_booking


async def start_trip(
    booking_id: str,
    owner_id: str
):

    # -----------------------------------------
    # Validate booking ID
    # -----------------------------------------

    if not ObjectId.is_valid(booking_id):
        return None

    # -----------------------------------------
    # Find booking
    # -----------------------------------------

    booking = await booking_collection.find_one(
        {
            "_id": ObjectId(booking_id)
        }
    )

    if booking is None:
        return None

    # -----------------------------------------
    # Verify owner
    # -----------------------------------------

    if str(booking.get("owner_id")) != str(owner_id):
        return "forbidden"

    # -----------------------------------------
    # Booking must be accepted
    # -----------------------------------------

    if booking.get("status") != "Accepted":
        return "invalid_status"

    # -----------------------------------------
    # Customer must complete payment
    # -----------------------------------------

    if booking.get("payment_status") != "Paid":
        return "payment_required"

    # -----------------------------------------
    # Start trip
    # -----------------------------------------

    started_at = datetime.now(timezone.utc)

    await booking_collection.update_one(
        {
            "_id": ObjectId(booking_id)
        },
        {
            "$set": {
                "status": "Ongoing",
                "trip_started_at": started_at
            }
        }
    )

    # -----------------------------------------
    # Vehicle unavailable during trip
    # -----------------------------------------

    vehicle_id = booking.get("vehicle_id")

    if vehicle_id and ObjectId.is_valid(vehicle_id):

        await vehicle_collection.update_one(
            {
                "_id": ObjectId(vehicle_id)
            },
            {
                "$set": {
                    "availability": False
                }
            }
        )

    # -----------------------------------------
    # Return updated booking
    # -----------------------------------------

    updated_booking = await booking_collection.find_one(
        {
            "_id": ObjectId(booking_id)
        }
    )

    updated_booking["id"] = str(
        updated_booking["_id"]
    )

    return updated_booking


async def complete_trip(
    booking_id: str,
    owner_id: str
):

    # -----------------------------------------
    # Validate booking ID
    # -----------------------------------------

    if not ObjectId.is_valid(booking_id):
        return None

    # -----------------------------------------
    # Find booking
    # -----------------------------------------

    booking = await booking_collection.find_one(
        {
            "_id": ObjectId(booking_id)
        }
    )

    if booking is None:
        return None

    # -----------------------------------------
    # Verify owner
    # -----------------------------------------

    if str(booking.get("owner_id")) != str(owner_id):
        return "forbidden"

    # -----------------------------------------
    # Only ongoing trip can be completed
    # -----------------------------------------

    if booking.get("status") != "Ongoing":
        return "invalid_status"

    # -----------------------------------------
    # Complete trip
    # -----------------------------------------

    completed_at = datetime.now(timezone.utc)

    await booking_collection.update_one(
        {
            "_id": ObjectId(booking_id)
        },
        {
            "$set": {
                "status": "Completed",
                "trip_completed_at": completed_at
            }
        }
    )

    # -----------------------------------------
    # Make vehicle available again
    # -----------------------------------------

    vehicle_id = booking.get("vehicle_id")

    if vehicle_id and ObjectId.is_valid(vehicle_id):

        await vehicle_collection.update_one(
            {
                "_id": ObjectId(vehicle_id)
            },
            {
                "$set": {
                    "availability": True
                }
            }
        )

    # -----------------------------------------
    # Return updated booking
    # -----------------------------------------

    updated_booking = await booking_collection.find_one(
        {
            "_id": ObjectId(booking_id)
        }
    )

    updated_booking["id"] = str(
        updated_booking["_id"]
    )

    return updated_booking



# OWNER VIEW CUSTOMER DOCUMENTS

async def get_booking_documents(
    booking_id: str,
    owner_id: str,
):

    # Find booking

    booking = await booking_collection.find_one(
        {"_id": ObjectId(booking_id)}
    )

    if not booking:
        return None

    # Verify owner

    vehicle = await vehicle_collection.find_one(
        {
            "_id": ObjectId(booking["vehicle_id"])
        }
    )

    if not vehicle:
        return None

    if str(vehicle["owner_id"]) != str(owner_id):
        return "forbidden"

    # Find customer document

    document = await document_collection.find_one(
        {
            "user_id": booking["customer_id"]
        }
    )

    if not document:
        return "documents_not_uploaded"

    document["id"] = str(document["_id"])
    del document["_id"]

    return document