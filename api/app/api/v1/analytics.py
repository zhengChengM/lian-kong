from fastapi import APIRouter, Depends, Path, Query

from app.api.deps import get_analytics_service
from app.core.response import success
from app.schemas.admin import AnalyticsOut, AnomalyOut, HandledRequest
from app.schemas.common import ApiResponse
from app.services.analytics import AnalyticsService

router = APIRouter(tags=["PC 管理端 · 扫码分析"])


@router.get(
    "/analytics/overview",
    response_model=ApiResponse[AnalyticsOut],
    summary="扫码分析聚合数据",
)
async def analytics_overview(
    range_key: str = Query("30d", alias="range", pattern="^(7d|30d)$"),
    service: AnalyticsService = Depends(get_analytics_service),
):
    return success(await service.overview(range_key))


@router.patch(
    "/anomalies/{anomaly_id}/handled",
    response_model=ApiResponse[AnomalyOut],
    summary="标记异常扫码处理状态",
)
async def mark_anomaly(
    anomaly_id: str = Path(..., min_length=1, max_length=64),
    payload: HandledRequest = HandledRequest(),
    service: AnalyticsService = Depends(get_analytics_service),
):
    return success(
        await service.mark_anomaly(anomaly_id, payload.handled), message="处理状态已更新"
    )
