from datetime import datetime

def create_vehicle_document(vehicle_data: dict, owner_id: str):
    return {
        "owner_id": owner_id,
        "brand": vehicle_data["brand"],
        "model": vehicle_data["model"],
        "year": vehicle_data["year"],
        "fuel_type": vehicle_data["fuel_type"],
        "transmission": vehicle_data["transmission"],
        "seating_capacity": vehicle_data["seating_capacity"],
        "mileage": vehicle_data["mileage"],
        "rental_price": vehicle_data["rental_price"],
        "location": vehicle_data["location"],
        "description": vehicle_data.get("description"),
        "availability": True,
        "images": [],         
        "created_at": datetime.utcnow(),

        "average_rating": 0,
        "total_reviews": 0,
    }