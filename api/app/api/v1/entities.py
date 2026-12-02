from fastapi import APIRouter, Depends, Path, Query

from app.api.deps import get_entity_service
from app.core.response import success
from app.schemas.admin import EntityDetailOut, EntityPage
from app.schemas.common import ApiResponse
from app.services.entity import EntityService

router = APIRouter(tags=["PC 管理端 · 主体管理"])


@router.get("/entities", response_model=ApiResponse[EntityPage], summary="主体分页列表")
async def list_entities(
    keyword: str | None = Query(None, max_length=64),
    role: str | None = Query(None, max_length=32),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    service: EntityService = Depends(get_entity_service),
):
    return success(
        await service.list_items(keyword=keyword, role=role, page=page, page_size=page_size)
    )


@router.get(
    "/entities/{entity_id}",
    response_model=ApiResponse[EntityDetailOut],
    summary="主体详情与关联商品",
)
async def get_entity(
    entity_id: str = Path(..., min_length=1, max_length=64),
    service: EntityService = Depends(get_entity_service),
):
    return success(await service.detail(entity_id))
