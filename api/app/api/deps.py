from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.services.alert import AlertService
from app.services.analytics import AnalyticsService
from app.services.batch import BatchService
from app.services.cert import CertService
from app.services.code import CodeService
from app.services.dashboard import DashboardService
from app.services.entity import EntityService
from app.services.settings import SettingsService
from app.services.trace import TraceService


def get_trace_service(session: AsyncSession = Depends(get_session)) -> TraceService:
    return TraceService(session)


def get_dashboard_service(session: AsyncSession = Depends(get_session)) -> DashboardService:
    return DashboardService(session)


def get_batch_service(session: AsyncSession = Depends(get_session)) -> BatchService:
    return BatchService(session)


def get_code_service(session: AsyncSession = Depends(get_session)) -> CodeService:
    return CodeService(session)


def get_entity_service(session: AsyncSession = Depends(get_session)) -> EntityService:
    return EntityService(session)


def get_cert_service(session: AsyncSession = Depends(get_session)) -> CertService:
    return CertService(session)


def get_alert_service(session: AsyncSession = Depends(get_session)) -> AlertService:
    return AlertService(session)


def get_analytics_service(session: AsyncSession = Depends(get_session)) -> AnalyticsService:
    return AnalyticsService(session)


def get_settings_service(session: AsyncSession = Depends(get_session)) -> SettingsService:
    return SettingsService(session)
