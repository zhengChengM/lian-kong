from datetime import date, datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ops import (
    Anomaly,
    ChannelStat,
    DailyStat,
    HourlyStat,
    RegionStat,
)
from app.repositories.base import BaseRepository


class AnalyticsRepository(BaseRepository[DailyStat]):
    model = DailyStat

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)

    async def daily_range(self, start_date: date, end_date: date) -> list[DailyStat]:
        stmt = (
            select(DailyStat)
            .where(DailyStat.stat_date >= start_date, DailyStat.stat_date <= end_date)
            .order_by(DailyStat.stat_date.asc())
        )
        return list((await self.session.execute(stmt)).scalars().all())

    async def today_stat(self) -> DailyStat | None:
        from app.core.time import today_local

        stmt = select(DailyStat).where(DailyStat.stat_date == today_local())
        return (await self.session.execute(stmt)).scalar_one_or_none()

    async def regions(self) -> list[RegionStat]:
        stmt = select(RegionStat).order_by(RegionStat.scans.desc())
        return list((await self.session.execute(stmt)).scalars().all())

    async def channels(self) -> list[ChannelStat]:
        stmt = select(ChannelStat).order_by(ChannelStat.scans.desc())
        return list((await self.session.execute(stmt)).scalars().all())

    async def hourly(self) -> list[HourlyStat]:
        stmt = select(HourlyStat).order_by(HourlyStat.hour.asc())
        return list((await self.session.execute(stmt)).scalars().all())

    async def list_anomalies(
        self, *, handled: bool | None = None, limit: int = 100
    ) -> list[Anomaly]:
        stmt = select(Anomaly)
        if handled is not None:
            stmt = stmt.where(Anomaly.handled.is_(handled))
        stmt = stmt.order_by(Anomaly.time.desc()).limit(limit)
        return list((await self.session.execute(stmt)).scalars().all())

    async def count_anomalies(self, *, since: datetime | None = None) -> int:
        stmt = select(func.count(Anomaly.id))
        if since is not None:
            stmt = stmt.where(Anomaly.time >= since)
        return int((await self.session.execute(stmt)).scalar() or 0)

    async def count_unhandled_anomalies(self) -> int:
        stmt = select(func.count(Anomaly.id)).where(Anomaly.handled.is_(False))
        return int((await self.session.execute(stmt)).scalar() or 0)

    async def count_regions(self) -> int:
        return int((await self.session.execute(select(func.count(RegionStat.id)))).scalar() or 0)

    async def total_queries(self) -> int:
        stmt = select(func.coalesce(func.sum(DailyStat.query_count), 0))
        return int((await self.session.execute(stmt)).scalar() or 0)


__all__ = ["AnalyticsRepository"]
