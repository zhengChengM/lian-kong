from fastapi import APIRouter, Depends

from app.api.deps import get_settings_service
from app.core.response import success
from app.schemas.admin import SettingsOut, SettingsUpdateRequest
from app.schemas.common import ApiResponse
from app.services.settings import SettingsService

router = APIRouter(tags=["PC 管理端 · 系统设置"])


@router.get("/settings", response_model=ApiResponse[SettingsOut], summary="获取平台设置")
async def get_settings(service: SettingsService = Depends(get_settings_service)):
    return success(await service.get())


@router.put("/settings", response_model=ApiResponse[SettingsOut], summary="更新平台设置")
async def update_settings(
    payload: SettingsUpdateRequest,
    service: SettingsService = Depends(get_settings_service),
):
    return success(await service.update(payload), message="平台设置已保存")
