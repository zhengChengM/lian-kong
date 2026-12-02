from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.core.time import now_local
from app.repositories.alert import AlertRepository
from app.schemas.admin import AlertOut


class AlertService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.alert_repo = AlertRepository(session)

    async def list_items(self, *, handled: bool | None = None, limit: int = 20) -> list[AlertOut]:
        items = await self.alert_repo.list_latest(limit=limit, handled=handled)
        return [AlertOut.model_validate(item) for item in items]

    async def mark(self, alert_id: str, handled: bool) -> AlertOut:
        alert = await self.alert_repo.get(alert_id)
        if alert is None:
            raise NotFoundError("预警记录不存在", code=40404)
        alert.handled = handled
        alert.handled_at = now_local() if handled else None
        await self.session.commit()
        await self.session.refresh(alert)
        return AlertOut.model_validate(alert)
