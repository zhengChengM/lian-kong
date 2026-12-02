from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.code import TraceCode
from app.repositories.base import BaseRepository


class CodeRepository(BaseRepository[TraceCode]):
    model = TraceCode

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)

    @staticmethod
    def _filters(keyword: str | None, product_code: str | None, status: str | None):
        conditions = []
        if keyword and keyword.strip():
            pattern = f"%{keyword.strip().lower()}%"
            conditions.append(
                or_(
                    func.lower(TraceCode.code).like(pattern),
                    func.lower(TraceCode.batch_no).like(pattern),
                )
            )
        if product_code:
            conditions.append(TraceCode.product_code == product_code)
        if status:
            conditions.append(TraceCode.status == status)
        return conditions

    async def paginate(
        self,
        *,
        keyword: str | None,
        product_code: str | None,
        status: str | None,
        page: int,
        page_size: int,
    ) -> tuple[list[TraceCode], int]:
        conditions = self._filters(keyword, product_code, status)
        total_stmt = select(func.count(TraceCode.code)).where(*conditions)
        total = int((await self.session.execute(total_stmt)).scalar() or 0)
        stmt = (
            select(TraceCode)
            .where(*conditions)
            .order_by(TraceCode.created_at.desc(), TraceCode.code.asc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        items = list((await self.session.execute(stmt)).scalars().all())
        return items, total

    async def count_by_status(self) -> dict[str, int]:
        stmt = select(TraceCode.status, func.count(TraceCode.code)).group_by(TraceCode.status)
        rows = (await self.session.execute(stmt)).all()
        return {row[0]: int(row[1]) for row in rows}

    async def list_codes_with_prefix(self, prefix: str) -> list[str]:
        stmt = select(TraceCode.code).where(TraceCode.code.like(f"{prefix}%"))
        return [row[0] for row in (await self.session.execute(stmt)).all()]

    async def add_many(self, items: list[TraceCode]) -> None:
        self.session.add_all(items)
        await self.session.flush()

    async def total(self) -> int:
        return int((await self.session.execute(select(func.count(TraceCode.code)))).scalar() or 0)
