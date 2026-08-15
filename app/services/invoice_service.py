import os

from bson import ObjectId

from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
)

from app.database.mongodb import (
    booking_collection,
    payment_collection,
    user_collection,
    vehicle_collection,
)


async def generate_invoice(booking_id: str):

    booking = await booking_collection.find_one(
        {
            "_id": ObjectId(booking_id)
        }
    )

    if booking is None:
        raise Exception("Booking not found")

    payment = await payment_collection.find_one(
        {
            "booking_id": booking_id,
            "payment_status": "Paid"
        }
    )

    if payment is None:
        raise Exception("Payment not found")
    
    customer = await user_collection.find_one(
        {
            "_id": ObjectId(booking["customer_id"])
        }
    )

    vehicle = await vehicle_collection.find_one(
        {
            "_id": ObjectId(booking["vehicle_id"])
        }
    )

    if customer is None or vehicle is None:
        raise Exception("Customer not found") or Exception("Vehicle not found")

    if not os.path.exists("invoices"):
        os.makedirs("invoices")

    file_path = os.path.join(
        "invoices",
        f"{booking_id}.pdf"
    )

    doc = SimpleDocTemplate(file_path)

    styles = getSampleStyleSheet()

    story = []

    story.append(
        Paragraph(
            "<b>SMART VEHICLE RENTAL</b>",
            styles["Title"]
        )
    )

    story.append(
        Paragraph(
            "<br/><b>INVOICE</b>",
            styles["Heading2"]
        )
    )

    story.append(
        Paragraph(
            f"<br/><b>Booking ID :</b> {booking_id}",
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            f"<b>Transaction ID :</b> {payment['transaction_id']}",
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            f"<b>Customer :</b> {customer['full_name']}",
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            f"<b>Email :</b> {customer['email']}",
            styles["Normal"]
        )
    )

    vehicle_name = ""

    if "brand" in vehicle:
        vehicle_name += vehicle["brand"]

    if "model" in vehicle:
        vehicle_name += f" {vehicle['model']}"

    if vehicle_name == "":
        vehicle_name = "Vehicle"

    story.append(
        Paragraph(
            f"<b>Vehicle :</b> {vehicle_name}",
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            f"<b>Pickup Date :</b> {booking['start_date']}",
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            f"<b>Return Date :</b> {booking['end_date']}",
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            f"<b>Payment Method :</b> {payment['payment_method']}",
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            f"<b>Amount Paid :</b> ₹{payment['amount']}",
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            f"<b>Payment Status :</b> {payment['payment_status']}",
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            "<br/><b>Thank you for choosing Smart Vehicle Rental.</b>",
            styles["Heading3"]
        )
    )

    doc.build(story)

    return file_path