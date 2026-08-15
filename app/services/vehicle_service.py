from app.database.mongodb import db , user_collection , vehicle_collection
from app.models.vehicle_model import create_vehicle_document
from bson import ObjectId
from pymongo import ReturnDocument
from fastapi import UploadFile
import os
import uuid
from pathlib import Path



vehicles_collection = db.vehicles


# ============================================================
# ADD OWNER NAME TO VEHICLES
# ============================================================

async def add_owner_names(vehicles: list):

    if not vehicles:
        return vehicles

    # --------------------------------------------------------
    # Collect unique owner IDs
    # --------------------------------------------------------

    owner_ids = set()

    for vehicle in vehicles:

        owner_id = vehicle.get("owner_id")

        if owner_id and ObjectId.is_valid(owner_id):
            owner_ids.add(owner_id)

    # --------------------------------------------------------
    # Default value
    # --------------------------------------------------------

    for vehicle in vehicles:
        vehicle["owner_name"] = "Vehicle Owner"

    if not owner_ids:
        return vehicles

    # --------------------------------------------------------
    # Convert IDs to ObjectId
    # --------------------------------------------------------

    object_ids = [
        ObjectId(owner_id)
        for owner_id in owner_ids
    ]

    # --------------------------------------------------------
    # Get owners in ONE database query
    # --------------------------------------------------------

    owners_cursor = user_collection.find(
        {
            "_id": {
                "$in": object_ids
            }
        },
        {
            "full_name": 1
        }
    )

    owner_map = {}

    async for owner in owners_cursor:

        owner_map[
            str(owner["_id"])
        ] = owner.get(
            "full_name",
            "Vehicle Owner"
        )

    # --------------------------------------------------------
    # Attach owner name to each vehicle
    # --------------------------------------------------------

    for vehicle in vehicles:

        owner_id = vehicle.get(
            "owner_id"
        )

        vehicle["owner_name"] = owner_map.get(
            owner_id,
            "Vehicle Owner"
        )

    return vehicles

async def add_vehicle(vehicle, owner_id):

    vehicle_dict = vehicle.model_dump()

    document = create_vehicle_document(
        vehicle_dict,
        owner_id
    )

    result = await vehicles_collection.insert_one(document)

    document["id"] = str(result.inserted_id)

    return document


async def get_my_vehicles(owner_id: str):

    vehicles = []

    cursor = vehicles_collection.find(
        {
            "owner_id": owner_id
        }
    )

    async for vehicle in cursor:
        vehicle["id"] = str(vehicle["_id"])
        vehicle.pop("_id")

        vehicles.append(vehicle)

    return vehicles


async def get_all_vehicles(
    page: int = 1,
    limit: int = 10,
    sort_by: str = "created_at",
    order: int = -1
):

    skip = (page - 1) * limit

    total = await vehicles_collection.count_documents({})

    vehicles = []

    cursor = (
        vehicles_collection.find()
        .sort(sort_by, order)
        .skip(skip)
        .limit(limit)
    )

    async for vehicle in cursor:

        vehicle["id"] = str(
            vehicle["_id"]
        )

        vehicle.pop(
            "_id",
            None
        )

        vehicles.append(vehicle)

    # ========================================================
    # ADD OWNER NAMES
    # ========================================================

    vehicles = await add_owner_names(
        vehicles
    )

    return {
        "page": page,
        "limit": limit,
        "total": total,
        "total_pages": (
            (total + limit - 1) // limit
        ),
        "vehicles": vehicles
    }


async def advanced_search(
    brand: str | None = None,
    model: str | None = None,
    fuel_type: str | None = None,
    transmission: str | None = None,
    seating_capacity: int | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    location: str | None = None,
):

    filters = {}

    if brand:
        filters["brand"] = {
            "$regex": brand,
            "$options": "i"
        }

    if model:
        filters["model"] = {
            "$regex": model,
            "$options": "i"
        }

    if fuel_type:
        filters["fuel_type"] = fuel_type

    if transmission:
        filters["transmission"] = transmission

    if seating_capacity:
        filters["seating_capacity"] = seating_capacity

    if location:
        filters["location"] = {
            "$regex": location,
            "$options": "i"
        }

    if min_price is not None or max_price is not None:

        filters["rental_price"] = {}

        if min_price is not None:
            filters["rental_price"]["$gte"] = min_price

        if max_price is not None:
            filters["rental_price"]["$lte"] = max_price

    vehicles = []

    cursor = vehicles_collection.find(filters)

    async for vehicle in cursor:

        vehicle["id"] = str(
        vehicle["_id"]
    )

    vehicle.pop(
        "_id",
        None
    )

    vehicles.append(vehicle)


# ============================================================
# ADD OWNER NAMES
# ============================================================

    vehicles = await add_owner_names(
        vehicles
)

    return vehicles


async def get_vehicle_by_id(vehicle_id: str):

    vehicle = await vehicles_collection.find_one(
        {
            "_id": ObjectId(vehicle_id)
        }
    )

    if vehicle is None:
        return None

    vehicle["id"] = str(vehicle["_id"])
    vehicle.pop("_id")

    return vehicle


async def update_vehicle(
    vehicle_id: str,
    owner_id: str,
    vehicle_data
):

    update_data = vehicle_data.model_dump(exclude_unset=True)

    vehicle = await vehicles_collection.find_one(
        {
            "_id": ObjectId(vehicle_id)
        }
    )

    if vehicle is None:
        return None

    if vehicle["owner_id"] != owner_id:
        return "forbidden"

    updated_vehicle = await vehicles_collection.find_one_and_update(
        {
            "_id": ObjectId(vehicle_id)
        },
        {
            "$set": update_data
        },
        return_document=ReturnDocument.AFTER
    )

    updated_vehicle["id"] = str(updated_vehicle["_id"])
    updated_vehicle.pop("_id")

    return updated_vehicle


async def delete_vehicle(
    vehicle_id: str,
    owner_id: str
):

    vehicle = await vehicles_collection.find_one(
        {
            "_id": ObjectId(vehicle_id)
        }
    )

    if vehicle is None:
        return None

    if vehicle["owner_id"] != owner_id:
        return "forbidden"

    await vehicles_collection.delete_one(
        {
            "_id": ObjectId(vehicle_id)
        }
    )

    return True

async def upload_vehicle_images(
    vehicle_id: str,
    owner_id: str,
    files: list[UploadFile]
):

    # ============================================================
    # VALIDATE VEHICLE ID
    # ============================================================

    if not ObjectId.is_valid(vehicle_id):
        return None

    vehicle = await vehicles_collection.find_one(
        {
            "_id": ObjectId(vehicle_id)
        }
    )

    if vehicle is None:
        return None

    # ============================================================
    # CHECK OWNER
    # ============================================================

    if vehicle["owner_id"] != owner_id:
        return "forbidden"

    # ============================================================
    # CORRECT UPLOAD DIRECTORY
    # ============================================================

    # Project root
    PROJECT_ROOT = Path(__file__).resolve().parents[2]

    # Example:
    # E:\Smart vehicle rental\...\uploads\vehicles
    UPLOAD_DIR = PROJECT_ROOT / "uploads" / "vehicles"

    UPLOAD_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    print("==========================================")
    print("PROJECT ROOT =", PROJECT_ROOT)
    print("UPLOAD DIR   =", UPLOAD_DIR)
    print("==========================================")

    image_paths = []

    # ============================================================
    # SAVE EACH IMAGE
    # ============================================================

    for file in files:

        if not file.filename:
            continue

        # Get extension
        extension = Path(file.filename).suffix.lower()

        # Generate unique filename
        filename = f"{uuid.uuid4()}{extension}"

        # Physical file path
        filepath = UPLOAD_DIR / filename

        # Read uploaded file
        contents = await file.read()

        # Save file
        with open(filepath, "wb") as buffer:
            buffer.write(contents)

        # ========================================================
        # IMPORTANT:
        # Store RELATIVE URL path in MongoDB
        # NOT the Windows physical path
        # ========================================================

        relative_path = f"uploads/vehicles/{filename}"

        image_paths.append(relative_path)

        print("==========================================")
        print("ORIGINAL FILE =", file.filename)
        print("SAVED FILE    =", filepath)
        print("DB PATH       =", relative_path)
        print("FILE EXISTS   =", filepath.exists())
        print("==========================================")

    # ============================================================
    # NOTHING UPLOADED
    # ============================================================

    if not image_paths:
        return vehicle

    # ============================================================
    # UPDATE MONGODB
    # ============================================================

    await vehicles_collection.update_one(
        {
            "_id": ObjectId(vehicle_id)
        },
        {
            "$push": {
                "images": {
                    "$each": image_paths
                }
            }
        }
    )

    # ============================================================
    # GET UPDATED VEHICLE
    # ============================================================

    updated_vehicle = await vehicles_collection.find_one(
        {
            "_id": ObjectId(vehicle_id)
        }
    )

    updated_vehicle["id"] = str(
        updated_vehicle["_id"]
    )

    updated_vehicle.pop(
        "_id",
        None
    )

    return updated_vehicle

async def delete_vehicle_image(
    vehicle_id: str,
    owner_id: str,
    image_path: str
):

    # ============================================================
    # VALIDATE VEHICLE ID
    # ============================================================

    if not ObjectId.is_valid(vehicle_id):
        return None

    vehicle = await vehicles_collection.find_one(
        {
            "_id": ObjectId(vehicle_id)
        }
    )

    if vehicle is None:
        return None

    # ============================================================
    # CHECK OWNER
    # ============================================================

    if vehicle["owner_id"] != owner_id:
        return "forbidden"

    # ============================================================
    # GET STORED IMAGES
    # ============================================================

    images = vehicle.get(
        "images",
        []
    )

    stored_image = None

    # Normalize requested path
    normalized_requested = (
        image_path
        .replace("\\", "/")
        .strip()
    )

    # ============================================================
    # FIND IMAGE
    # ============================================================

    for image in images:

        normalized_stored = (
            image
            .replace("\\", "/")
            .strip()
        )

        # Normal exact match
        if normalized_stored == normalized_requested:
            stored_image = image
            break

        # Also support old absolute paths
        if Path(normalized_stored).name == Path(
            normalized_requested
        ).name:
            stored_image = image
            break

    if stored_image is None:
        return "image_not_found"

    # ============================================================
    # DELETE FROM MONGODB
    # ============================================================

    await vehicles_collection.update_one(
        {
            "_id": ObjectId(vehicle_id)
        },
        {
            "$pull": {
                "images": stored_image
            }
        }
    )

    # ============================================================
    # DELETE PHYSICAL FILE
    # ============================================================

    PROJECT_ROOT = Path(__file__).resolve().parents[2]

    normalized_stored = stored_image.replace(
        "\\",
        "/"
    )

    # ------------------------------------------------------------
    # If database has correct relative path
    # ------------------------------------------------------------

    if normalized_stored.startswith(
        "uploads/"
    ):

        physical_path = (
            PROJECT_ROOT /
            normalized_stored
        )

    # ------------------------------------------------------------
    # If database contains old absolute path
    # ------------------------------------------------------------

    else:

        physical_path = Path(
            normalized_stored
        )

    print("==========================================")
    print("IMAGE DELETE")
    print("DB PATH       =", stored_image)
    print("PHYSICAL PATH =", physical_path)
    print("EXISTS        =", physical_path.exists())
    print("==========================================")

    try:

        if physical_path.exists():
            physical_path.unlink()

            print(
                "IMAGE FILE DELETED SUCCESSFULLY"
            )

        else:

            print(
                "IMAGE FILE NOT FOUND ON DISK"
            )

    except OSError as e:

        print(
            "IMAGE FILE DELETE ERROR:",
            str(e)
        )

    return True


async def get_owner_garage(owner_id: str):

    try:

        # Validate ObjectId
        if not ObjectId.is_valid(owner_id):
            return None

        owner = await user_collection.find_one(
            {
                "_id": ObjectId(owner_id),
                "role": "owner"
            }
        )

        if owner is None:
            return None

        vehicles = []

        cursor = vehicle_collection.find(
            {
                "owner_id": owner_id
            }
        )

        async for vehicle in cursor:

            vehicle["id"] = str(vehicle["_id"])
            vehicle.pop("_id", None)

            vehicles.append(vehicle)

        owner_data = {

            "id": str(owner["_id"]),
            "full_name": owner.get("full_name"),
            "email": owner.get("email"),
            "phone": owner.get("phone"),
            "city": owner.get("city"),
            "about": owner.get("about", ""),
            "profile_image": owner.get("profile_image", ""),
            "cover_image": owner.get("cover_image", ""),
            "rating": owner.get("rating", 4.8),
            "total_reviews": owner.get("total_reviews", 0),

        }

        return {
            "owner": owner_data,
            "vehicles": vehicles
        }

    except Exception as e:

        print("GET OWNER GARAGE ERROR:", str(e))

        return None