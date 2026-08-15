import os

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from app.services.invoice_service import generate_invoice

router = APIRouter(
    prefix="/invoice",
    tags=["Invoice"]
)


@router.get("/{booking_id}")
async def download_invoice(
    booking_id: str
):

    pdf_path = await generate_invoice(booking_id)

    if pdf_path is None:
        raise HTTPException(
            status_code=404,
            detail="Invoice cannot be generated."
        )

    if not os.path.exists(pdf_path):
        raise HTTPException(
            status_code=404,
            detail="Invoice file not found."
        )

    return FileResponse(
        path=pdf_path,
        media_type="application/pdf",
        filename=f"Invoice_{booking_id}.pdf"
    )