from datetime import datetime


def create_coupon_document(coupon_data: dict):
    return {
        "code": coupon_data["code"].upper(),
        "discount_type": coupon_data["discount_type"],
        "discount_value": coupon_data["discount_value"],
        "max_discount": coupon_data["max_discount"],
        "minimum_booking_amount": coupon_data["minimum_booking_amount"],
        "expiry_date": coupon_data["expiry_date"],
        "usage_limit": coupon_data["usage_limit"],
        "used_count": 0,
        "is_active": True,
        "created_at": datetime.utcnow()
    }