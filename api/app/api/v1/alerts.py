from fastapi import APIRouter, Depends, Path, Query

from app.api.deps import get_alert_service
from app.core.response import success
from app.schemas.admin import AlertOut, HandledRequest
from app.schemas.common import ApiResponse
from app.services.alert import AlertService

router = APIRouter(tags=["PC 管理端 · 风险预警"])


@router.get("/alerts", response_model=ApiResponse[list[AlertOut]], summary="预警列表")
async def list_alerts(
    handled: bool | None = Query(None),
    limit: int = Query(20, ge=1, le=100),
    service: AlertService = Depends(get_alert_service),
):
    return success(await service.list_items(handled=handled, limit=limit))


@router.patch(
    "/alerts/{alert_id}/handled",
    response_model=ApiResponse[AlertOut],
    summary="标记预警处理状态",
)
async def mark_alert(
    alert_id: str = Path(..., min_length=1, max_length=64),
    payload: HandledRequest = HandledRequest(),
    service: AlertService = Depends(get_alert_service),
):
    return success(await service.mark(alert_id, payload.handled), message="处理状态已更新")
