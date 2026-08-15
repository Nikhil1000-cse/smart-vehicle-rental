from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.routers.auth import router as auth_router
from app.core.config import settings
from pathlib import Path
from app.routers import( 
    vehicle, 
    booking,
    auth, 
    payment,
    review, 
    favorite, 
    coupon, 
    dashboard,
    availability,
    notification,
    analytics,
    invoice,
    maintenance,
    admin,
    admin_users,
    admin_vehicle,
    admin_booking,
    admin_payment,
    admin_analytics,
    document,
    owner,
)

app = FastAPI(
    title="Smart Vehicle Rental API",
    version="1.0.0",
    openapi_version="3.0.3"
)

BASE_DIR = Path(__file__).resolve().parent.parent
UPLOADS_DIR = (BASE_DIR / "uploads")

UPLOADS_DIR.mkdir(
    parents=True,
    exist_ok=True
)

app.mount(
    "/uploads",
    StaticFiles(
        directory=str(UPLOADS_DIR)
    ),
    name="uploads"
)

app.include_router(auth_router)

@app.get("/")
async def home():
    return {"message": "Smart Vehicle Rental API"}


app.include_router(vehicle.router)
app.include_router(owner.router)
app.include_router(booking.router)
app.include_router(payment.router)
app.include_router(review.router)
app.include_router(favorite.router)
app.include_router(coupon.router)
app.include_router(dashboard.router)
app.include_router(availability.router)
app.include_router(notification.router)
app.include_router(analytics.router)
app.include_router(invoice.router)
app.include_router(maintenance.router)
app.include_router(admin.router)
app.include_router(admin_users.router)
app.include_router(admin_vehicle.router)
app.include_router(admin_booking.router)
app.include_router(admin_payment.router)
app.include_router(admin_analytics.router)
app.include_router(document.router)