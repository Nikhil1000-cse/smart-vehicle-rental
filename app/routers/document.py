from fastapi import (
    APIRouter,
    Depends,
    UploadFile,
    File,
    HTTPException,
)

from app.dependencies.auth_dependencies import (
    get_current_user,
    get_current_admin,
)

from app.services.document_service import (
    upload_documents,
    get_my_documents,
    get_document_by_user,
    get_all_documents,
    verify_document,
    reject_document,
    owner_verify_documents,
    delete_documents,
    get_documents_by_booking,
)

router = APIRouter(
    prefix="/documents",
    tags=["Documents"],
)


# =====================================================
# Customer Upload Documents
# =====================================================
@router.post("/upload")
async def upload_customer_documents(
    aadhaar: UploadFile = File(...),
    driving_license: UploadFile = File(...),
    current_user=Depends(get_current_user),
):

    document = await upload_documents(
        user_id=current_user["id"],
        aadhaar=aadhaar,
        driving_license=driving_license,
    )

    return {
        "success": True,
        "message": "Documents uploaded successfully.",
        "data": document,
    }

@router.put("/update")
async def update_customer_documents(
    aadhaar: UploadFile = File(...),
    driving_license: UploadFile = File(...),
    current_user=Depends(get_current_user),
):
    user_id = current_user["id"]

    document = await upload_documents(
        user_id=user_id,
        aadhaar=aadhaar,
        driving_license=driving_license,
    )

    return {
        "success": True,
        "message": "Documents updated successfully.",
        "data": document,
    }


# =====================================================
# Customer View Own Documents
# =====================================================

@router.get("/my")
async def my_documents(
    current_user=Depends(get_current_user),
):
    user_id = str(current_user["id"])

    document = await get_my_documents(user_id)

    if not document:
        raise HTTPException(
            status_code=404,
            detail="No documents found."
        )

    return {
        "success": True,
        "data": document,
    }


# =====================================================
# Owner View Customer Documents
# =====================================================

@router.get("/user/{user_id}")
async def customer_documents(
    user_id: str,
    current_user=Depends(get_current_user),
):
    """
    Used by vehicle owners to view a customer's
    uploaded Aadhaar and Driving License while
    reviewing a booking.
    """

    document = await get_document_by_user(user_id)

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Customer has not uploaded documents."
        )

    return {
        "success": True,
        "data": document,
    }


@router.get("/booking/{booking_id}")
async def booking_documents(
    booking_id: str,
    current_user=Depends(get_current_user),
):

    document = await get_documents_by_booking(booking_id)

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Documents not found."
        )

    return {
        "success": True,
        "data": document
    }


# =====================================================
# Admin View All Documents
# =====================================================

@router.get("/all")
async def all_documents(
    current_admin=Depends(get_current_admin),
):
    documents = await get_all_documents()

    return {
        "success": True,
        "count": len(documents),
        "data": documents,
    }


# =====================================================
# Admin Approve Document
# =====================================================

@router.put("/{user_id}/approve")
async def approve_document(
    user_id: str,
    current_admin=Depends(get_current_admin),
):
    admin_id = str(current_admin["id"])

    document = await verify_document(
        user_id=user_id,
        admin_id=admin_id,
    )

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    return {
        "success": True,
        "message": "Document approved successfully.",
        "data": document,
    }


# =====================================================
# Admin Reject Document
# =====================================================

@router.put("/{user_id}/reject")
async def reject_document_api(
    user_id: str,
    current_admin=Depends(get_current_admin),
):
    document = await reject_document(user_id)

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    return {
        "success": True,
        "message": "Document rejected.",
        "data": document,
    }

@router.put("/verify/{user_id}")
async def verify_documents(
    user_id: str,
    current_user=Depends(get_current_user),
):

    if current_user["role"] != "owner":
        raise HTTPException(
            status_code=403,
            detail="Only owner can verify documents."
        )

    success = await owner_verify_documents(
        user_id,
        current_user["id"],
    )

    if not success:
        raise HTTPException(
            status_code=404,
            detail="Documents not found."
        )

    return {
        "success": True,
        "message": "Documents verified successfully."
    }

@router.delete("/delete")
async def delete_customer_documents(
    current_user=Depends(get_current_user),
):
    result = await delete_documents(
        current_user["id"]
    )

    return {
        "success": True,
        "message": "Documents deleted successfully."
    }