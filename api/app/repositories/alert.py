from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ops import Alert
from app.repositories.base import BaseRepository


class AlertRepository(BaseRepository[Alert]):
    model = Alert

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)

    async def list_latest(self, limit: int = 20, handled: bool | None = None) -> list[Alert]:
        stmt = select(Alert)
        if handled is not None:
            stmt = stmt.where(Alert.handled.is_(handled))
        stmt = stmt.order_by(Alert.time.desc()).limit(limit)
        return list((await self.session.execute(stmt)).scalars().all())

    async def count_unhandled(self) -> int:
        stmt = select(func.count(Alert.id)).where(Alert.handled.is_(False))
        return int((await self.session.execute(stmt)).scalar() or 0)
