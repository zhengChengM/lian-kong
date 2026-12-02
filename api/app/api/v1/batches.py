from fastapi import APIRouter, Depends, Query

from app.api.deps import get_batch_service
from app.core.response import success
from app.schemas.admin import BatchPage
from app.schemas.common import ApiResponse
from app.services.batch import BatchService

router = APIRouter(tags=["PC 管理端 · 批次管理"])


@router.get("/batches", response_model=ApiResponse[BatchPage], summary="批次分页列表")
async def list_batches(
    keyword: str | None = Query(None, max_length=64),
    category: str | None = Query(None, max_length=32),
    status: str | None = Query(None, pattern="^(active|done|risk|pending)$"),
    page: int = Query(1, ge=1),
    page_size: int = Query(8, ge=1, le=100),
    service: BatchService = Depends(get_batch_service),
):
    return success(
        await service.list_items(
            keyword=keyword,
            category=category,
            status=status,
            page=page,
            page_size=page_size,
        )
    )
