import os
import shutil
from uuid import uuid4
from datetime import datetime
from bson import ObjectId
from fastapi import UploadFile
from pathlib import Path
from app.database.mongodb import document_collection, booking_collection

BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = BASE_DIR / "/uploads" / "documents"

UPLOAD_DIR.mkdir(
        parents=True,
        exist_ok=True
    )


# ==========================================
# Convert MongoDB document to JSON response
# ==========================================
def serialize_document(document):

    if not document:
        return None

    document["id"] = str(document["_id"])
    document.pop("_id", None)

    if document.get("aadhaar_image"):
        document["aadhaar_image"] = (
            f"http://127.0.0.1:8000/{document['aadhaar_image']}"
        )

    if document.get("driving_license_image"):
        document["driving_license_image"] = (
            f"http://127.0.0.1:8000/{document['driving_license_image']}"
        )

    return document


# ==========================================
# Upload Customer Documents
# ==========================================
async def upload_documents(
    user_id: str,
    aadhaar: UploadFile,
    driving_license: UploadFile,
):

    aadhaar_filename = f"{uuid4().hex}_{aadhaar.filename}"
    dl_filename = f"{uuid4().hex}_{driving_license.filename}"

    aadhaar_path = os.path.join(
        UPLOAD_DIR,
        aadhaar_filename
    )

    dl_path = os.path.join(
        UPLOAD_DIR,
        dl_filename
    )

    # Save Aadhaar
    with open(aadhaar_path, "wb") as buffer:
        shutil.copyfileobj(aadhaar.file, buffer)

    # Save Driving License
    with open(dl_path, "wb") as buffer:
        shutil.copyfileobj(driving_license.file, buffer)

    document = {
        "user_id": user_id,
        "aadhaar_image": f"uploads/documents/{aadhaar_filename}",
        "driving_license_image": f"uploads/documents/{dl_filename}",
        "status": "pending",
        "verified_by": None,
        "verified_at": None,
        "created_at": datetime.utcnow(),
    }

    print("=" * 60)
    print("DOCUMENT COLLECTION:", document_collection.name)
    print("DOCUMENT TO SAVE:")
    print(document)
    print("=" * 60)

    existing = await document_collection.find_one(
        {"user_id": user_id}
    )

    if existing:

        print("Existing document found. Updating...")

        await document_collection.update_one(
            {"user_id": user_id},
            {"$set": document},
        )

        updated = await document_collection.find_one(
            {"user_id": user_id}
        )

        print("Updated Document:", updated)

        return serialize_document(updated)

    print("Creating new document...")

    result = await document_collection.insert_one(document)

    print("INSERTED ID:", result.inserted_id)

    new_document = await document_collection.find_one(
        {"_id": result.inserted_id}
    )

    print("DOCUMENT FROM DATABASE:")
    print(new_document)

    return serialize_document(new_document)


# ==========================================
# Customer Documents
# ==========================================
async def get_my_documents(user_id: str):

    document = await document_collection.find_one(
        {"user_id": user_id}
    )

    print("MY DOCUMENT:", document)

    return serialize_document(document)


# ==========================================
# Get Document by User
# ==========================================
async def get_document_by_user(user_id: str):

    document = await document_collection.find_one(
        {"user_id": user_id}
    )

    return serialize_document(document)


# ==========================================
# Admin View All Documents
# ==========================================
async def get_all_documents():

    documents = []

    async for document in document_collection.find():

        documents.append(
            serialize_document(document)
        )

    print("TOTAL DOCUMENTS:", len(documents))

    return documents


# ==========================================
# Verify Documents
# ==========================================
async def verify_document(
    user_id: str,
    admin_id: str,
):

    await document_collection.update_one(
        {"user_id": user_id},
        {
            "$set": {
                "status": "verified",
                "verified_by": admin_id,
                "verified_at": datetime.utcnow(),
            }
        },
    )

    document = await document_collection.find_one(
        {"user_id": user_id}
    )

    return serialize_document(document)


# ==========================================
# Reject Documents
# ==========================================
async def reject_document(user_id: str):

    await document_collection.update_one(
        {"user_id": user_id},
        {
            "$set": {
                "status": "rejected",
                "verified_by": None,
                "verified_at": None,
            }
        },
    )

    document = await document_collection.find_one(
        {"user_id": user_id}
    )

    return serialize_document(document)


async def owner_verify_documents(
    user_id: str,
    owner_id: str,
):

    result = await document_collection.update_one(
        {
            "user_id": user_id
        },
        {
            "$set": {
                "owner_verified": True,
                "owner_verified_by": owner_id,
                "owner_verified_at": datetime.utcnow(),
            }
        }
    )

    return result.modified_count > 0

async def delete_documents(user_id: str):

    document = await document_collection.find_one(
        {"user_id": user_id}
    )

    if not document:
        return False

    if os.path.exists(document["aadhaar_image"]):
        os.remove(document["aadhaar_image"])

    if os.path.exists(document["driving_license_image"]):
        os.remove(document["driving_license_image"])

    await document_collection.delete_one(
        {"user_id": user_id}
    )

    return True

async def get_documents_by_booking(booking_id: str):

    booking = await booking_collection.find_one(
        {
            "_id": ObjectId(booking_id)
        }
    )

    if booking is None:
        return None

    user_id = booking["customer_id"]

    document = await document_collection.find_one(
        {
            "user_id": user_id
        }
    )

    if document is None:
        return None

    return serialize_document(document)