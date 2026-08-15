from fastapi import APIRouter, Depends
from app.services.admin_analytics_service import dashboard_statistics
from app.dependencies.auth_dependencies import get_current_admin

router = APIRouter(prefix="/admin/analytics", tags=["Admin Analytics"])

@router.get("/dashboard")
async def admin_dashboard(current_admin=Depends(get_current_admin)):
    return await dashboard_statistics()