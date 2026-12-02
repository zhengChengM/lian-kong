from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.batch import Batch
from app.repositories.base import BaseRepository


class BatchRepository(BaseRepository[Batch]):
    model = Batch

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)

    @staticmethod
    def _filters(keyword: str | None, category: str | None, status: str | None):
        conditions = []
        if keyword and keyword.strip():
            pattern = f"%{keyword.strip().lower()}%"
            conditions.append(
                or_(
                    func.lower(Batch.batch_no).like(pattern),
                    func.lower(Batch.product_name).like(pattern),
                )
            )
        if category:
            conditions.append(Batch.category == category)
        if status:
            conditions.append(Batch.status == status)
        return conditions

    async def paginate(
        self,
        *,
        keyword: str | None,
        category: str | None,
        status: str | None,
        page: int,
        page_size: int,
    ) -> tuple[list[Batch], int]:
        conditions = self._filters(keyword, category, status)
        total_stmt = select(func.count(Batch.id)).where(*conditions)
        total = int((await self.session.execute(total_stmt)).scalar() or 0)
        stmt = (
            select(Batch)
            .where(*conditions)
            .order_by(Batch.updated_at.desc(), Batch.batch_no.asc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        items = list((await self.session.execute(stmt)).scalars().all())
        return items, total

    async def count_by_status(self) -> dict[str, int]:
        stmt = select(Batch.status, func.count(Batch.id)).group_by(Batch.status)
        rows = (await self.session.execute(stmt)).all()
        return {row[0]: int(row[1]) for row in rows}

    async def list_categories(self) -> list[str]:
        stmt = select(Batch.category).distinct().order_by(Batch.category.asc())
        return [row[0] for row in (await self.session.execute(stmt)).all() if row[0]]
