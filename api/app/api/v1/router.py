from fastapi import APIRouter

from app.api.v1 import alerts, analytics, batches, certs, codes, dashboard, entities, settings, trace

api_router = APIRouter()
api_router.include_router(trace.router)
api_router.include_router(dashboard.router)
api_router.include_router(batches.router)
api_router.include_router(codes.router)
api_router.include_router(entities.router)
api_router.include_router(certs.router)
api_router.include_router(analytics.router)
api_router.include_router(alerts.router)
api_router.include_router(settings.router)
