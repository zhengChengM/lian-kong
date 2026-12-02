from fastapi import APIRouter, Depends, Path, Query

from app.api.deps import get_trace_service
from app.core.response import success
from app.schemas.common import ApiResponse
from app.schemas.trace import PlatformStatOut, SampleCodeOut, TraceProductOut
from app.services.trace import TraceService

router = APIRouter(tags=["移动端 · 溯源查询"])


@router.get("/trace/samples", response_model=ApiResponse[list[TraceProductOut]], summary="示例商品")
async def list_samples(
    limit: int = Query(20, ge=1, le=100),
    service: TraceService = Depends(get_trace_service),
):
    return success(await service.list_samples(limit))


@router.get(
    "/trace/sample-codes",
    response_model=ApiResponse[list[SampleCodeOut]],
    summary="示例溯源码",
)
async def list_sample_codes(service: TraceService = Depends(get_trace_service)):
    return success(await service.list_sample_codes())


@router.get(
    "/trace/{code}",
    response_model=ApiResponse[TraceProductOut],
    summary="按溯源码查询全链路",
)
async def get_trace(
    code: str = Path(..., min_length=6, max_length=32),
    service: TraceService = Depends(get_trace_service),
):
    return success(await service.get_by_code(code))


@router.get(
    "/stats/overview",
    response_model=ApiResponse[list[PlatformStatOut]],
    summary="移动端平台核心指标",
)
async def stats_overview(service: TraceService = Depends(get_trace_service)):
    return success(await service.stats_overview())
