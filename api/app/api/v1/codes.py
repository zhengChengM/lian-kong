from fastapi import APIRouter, Depends, Query

from app.api.deps import get_code_service
from app.core.response import success
from app.schemas.admin import CodeGenerateRequest, CodeOut, CodePage
from app.schemas.common import ApiResponse
from app.services.code import CodeService

router = APIRouter(tags=["PC 管理端 · 溯源码管理"])


@router.get("/codes", response_model=ApiResponse[CodePage], summary="溯源码分页列表")
async def list_codes(
    keyword: str | None = Query(None, max_length=64),
    product_code: str | None = Query(None, max_length=32),
    status: str | None = Query(None, pattern="^(idle|active|scanned|risk)$"),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    service: CodeService = Depends(get_code_service),
):
    return success(
        await service.list_items(
            keyword=keyword,
            product_code=product_code,
            status=status,
            page=page,
            page_size=page_size,
        )
    )


@router.post("/codes/generate", response_model=ApiResponse[list[CodeOut]], summary="批量生成溯源码")
async def generate_codes(
    payload: CodeGenerateRequest,
    service: CodeService = Depends(get_code_service),
):
    return success(await service.generate(payload), message="溯源码生成成功")
