from fastapi import APIRouter, Depends
from app.dependencies.auth_dependencies import get_current_user
from app.database.mongodb import db

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/dashboard")
async def admin_dashboard(current_user=Depends(get_current_user)):

    if current_user.get("role") != "admin":
        return {"message": "Unauthorized"}

    total_customers = await db.users.count_documents({"role": "customer"})
    total_owners = await db.users.count_documents({"role": "owner"})
    total_vehicles = await db.vehicles.count_documents({})
    total_bookings = await db.bookings.count_documents({})
    total_reviews = await db.reviews.count_documents({})

    pending_vehicles = await db.vehicles.count_documents(
        {"status": "Pending"}
    )

    pending_bookings = await db.bookings.count_documents(
        {"status": "Pending"}
    )

    revenue = 0

    async for payment in db.payments.find({"status": "Paid"}):
        revenue += payment.get("amount", 0)

    return {
        "customers": total_customers,
        "owners": total_owners,
        "vehicles": total_vehicles,
        "bookings": total_bookings,
        "reviews": total_reviews,
        "pending_vehicles": pending_vehicles,
        "pending_bookings": pending_bookings,
        "revenue": revenue,
    }