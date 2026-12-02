from fastapi import APIRouter, Depends, Query

from app.api.deps import get_dashboard_service
from app.core.response import success
from app.schemas.admin import DashboardOut
from app.schemas.common import ApiResponse
from app.services.dashboard import DashboardService

router = APIRouter(tags=["PC 管理端 · 数据看板"])


@router.get(
    "/dashboard/overview",
    response_model=ApiResponse[DashboardOut],
    summary="数据看板聚合数据",
)
async def dashboard_overview(
    range_key: str = Query("7d", alias="range", pattern="^(7d|30d)$"),
    service: DashboardService = Depends(get_dashboard_service),
):
    return success(await service.overview(range_key))
