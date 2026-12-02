from fastapi import APIRouter, Depends, Query

from app.api.deps import get_cert_service
from app.core.response import success
from app.schemas.admin import CertCreateRequest, CertOut, CertPage
from app.schemas.common import ApiResponse
from app.services.cert import CertService

router = APIRouter(tags=["PC 管理端 · 凭证管理"])


@router.get("/certs", response_model=ApiResponse[CertPage], summary="凭证分页列表")
async def list_certs(
    keyword: str | None = Query(None, max_length=64),
    status: str | None = Query(None, pattern="^(valid|expiring|expired)$"),
    page: int = Query(1, ge=1),
    page_size: int = Query(8, ge=1, le=100),
    service: CertService = Depends(get_cert_service),
):
    return success(
        await service.list_items(keyword=keyword, status=status, page=page, page_size=page_size)
    )


@router.post("/certs", response_model=ApiResponse[CertOut], summary="新增凭证")
async def create_cert(
    payload: CertCreateRequest,
    service: CertService = Depends(get_cert_service),
):
    return success(await service.create(payload), message="凭证已保存并提交上链")
