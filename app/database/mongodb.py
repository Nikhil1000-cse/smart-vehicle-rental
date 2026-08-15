from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import settings

client = AsyncIOMotorClient(settings.MONGODB_URL)

db = client[settings.DATABASE_NAME]

user_collection = db["users"]
vehicle_collection = db["vehicles"]
booking_collection = db["bookings"]
payment_collection = db["payments"]
review_collection = db["reviews"]
favorite_collection = db["favorites"]
coupon_collection = db["coupons"]
notification_collection = db["notifications"]
invoice_collection = db["invoices"]
maintenance_collection = db["maintenance"]
document_collection = db["documents"]