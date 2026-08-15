from datetime import datetime


def create_favorite_document(
    customer_id: str,
    vehicle_id: str
):
    return {
        "customer_id": customer_id,
        "vehicle_id": vehicle_id,
        "created_at": datetime.utcnow()
    }