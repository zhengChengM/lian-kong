from datetime import date

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.trace import Entity
from app.repositories.base import BaseRepository


class EntityRepository(BaseRepository[Entity]):
    model = Entity

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)

    @staticmethod
    def _filters(keyword: str | None, role: str | None):
        conditions = []
        if keyword and keyword.strip():
            pattern = f"%{keyword.strip().lower()}%"
            conditions.append(
                or_(
                    func.lower(Entity.name).like(pattern),
                    func.lower(Entity.credit_code).like(pattern),
                )
            )
        if role:
            conditions.append(Entity.role == role)
        return conditions

    async def paginate(
        self, *, keyword: str | None, role: str | None, page: int, page_size: int
    ) -> tuple[list[Entity], int]:
        conditions = self._filters(keyword, role)
        total_stmt = select(func.count(Entity.id)).where(*conditions)
        total = int((await self.session.execute(total_stmt)).scalar() or 0)
        stmt = (
            select(Entity)
            .where(*conditions)
            .order_by(Entity.joined_at.desc(), Entity.name.asc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        items = list((await self.session.execute(stmt)).scalars().all())
        return items, total

    async def get_with_products(self, entity_id: str) -> Entity | None:
        stmt = (
            select(Entity)
            .options(selectinload(Entity.products))
            .where(Entity.id == entity_id)
        )
        return (await self.session.execute(stmt)).scalar_one_or_none()

    async def stats(self, month_start: date) -> dict[str, int]:
        total = int((await self.session.execute(select(func.count(Entity.id)))).scalar() or 0)
        verified = int(
            (
                await self.session.execute(
                    select(func.count(Entity.id)).where(Entity.verified.is_(True))
                )
            ).scalar()
            or 0
        )
        monthly_new = int(
            (
                await self.session.execute(
                    select(func.count(Entity.id)).where(Entity.joined_at >= month_start)
                )
            ).scalar()
            or 0
        )
        return {
            "total": total,
            "verified": verified,
            "pending": total - verified,
            "monthly_new": monthly_new,
        }

    async def list_roles(self) -> list[str]:
        stmt = select(Entity.role).distinct().order_by(Entity.role.asc())
        return [row[0] for row in (await self.session.execute(stmt)).all() if row[0]]
