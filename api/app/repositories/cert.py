from datetime import date, timedelta

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.time import today_local
from app.models.trace import TraceCertificate
from app.repositories.base import BaseRepository


class CertRepository(BaseRepository[TraceCertificate]):
    model = TraceCertificate

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)

    @staticmethod
    def _filters(keyword: str | None, status: str | None):
        conditions = []
        if keyword and keyword.strip():
            pattern = f"%{keyword.strip().lower()}%"
            conditions.append(
                or_(
                    func.lower(TraceCertificate.name).like(pattern),
                    func.lower(TraceCertificate.no).like(pattern),
                    func.lower(TraceCertificate.entity).like(pattern),
                )
            )
        today = today_local()
        if status == "expired":
            conditions.append(TraceCertificate.expires_at < today)
        elif status == "expiring":
            conditions.append(TraceCertificate.expires_at >= today)
            conditions.append(TraceCertificate.expires_at <= today + timedelta(days=30))
        elif status == "valid":
            conditions.append(TraceCertificate.expires_at > today + timedelta(days=30))
        return conditions

    async def paginate(
        self, *, keyword: str | None, status: str | None, page: int, page_size: int
    ) -> tuple[list[TraceCertificate], int]:
        conditions = self._filters(keyword, status)
        total_stmt = select(func.count(TraceCertificate.id)).where(*conditions)
        total = int((await self.session.execute(total_stmt)).scalar() or 0)
        stmt = (
            select(TraceCertificate)
            .where(*conditions)
            .order_by(TraceCertificate.expires_at.asc(), TraceCertificate.name.asc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        items = list((await self.session.execute(stmt)).scalars().all())
        return items, total

    async def get_by_no(self, no: str) -> TraceCertificate | None:
        stmt = select(TraceCertificate).where(TraceCertificate.no == no)
        return (await self.session.execute(stmt)).scalar_one_or_none()

    async def counts(self) -> dict[str, int]:
        today = today_local()
        total = int(
            (await self.session.execute(select(func.count(TraceCertificate.id)))).scalar() or 0
        )
        expired = int(
            (
                await self.session.execute(
                    select(func.count(TraceCertificate.id)).where(
                        TraceCertificate.expires_at < today
                    )
                )
            ).scalar()
            or 0
        )
        expiring = int(
            (
                await self.session.execute(
                    select(func.count(TraceCertificate.id)).where(
                        TraceCertificate.expires_at >= today,
                        TraceCertificate.expires_at <= today + timedelta(days=30),
                    )
                )
            ).scalar()
            or 0
        )
        return {
            "total": total,
            "valid": total - expired - expiring,
            "expiring": expiring,
            "expired": expired,
        }
