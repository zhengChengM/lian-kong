from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.code import TraceCode
from app.models.trace import TraceNode, TraceProduct
from app.repositories.base import BaseRepository


class TraceRepository(BaseRepository[TraceProduct]):
    model = TraceProduct

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)

    @staticmethod
    def _with_relations():
        return select(TraceProduct).options(
            selectinload(TraceProduct.nodes),
            selectinload(TraceProduct.certificates),
            selectinload(TraceProduct.entities),
        )

    async def get_by_code(self, code: str) -> TraceProduct | None:
        stmt = self._with_relations().where(
            func.upper(TraceProduct.trace_code) == code.strip().upper()
        )
        return (await self.session.execute(stmt)).scalar_one_or_none()

    async def list_samples(self, limit: int = 20) -> list[TraceProduct]:
        stmt = (
            self._with_relations()
            .order_by(TraceProduct.sort_order.asc(), TraceProduct.trace_code.asc())
            .limit(limit)
        )
        return list((await self.session.execute(stmt)).scalars().all())

    async def scan_stats(self, product_id: str) -> tuple[int, datetime | None, datetime | None]:
        stmt = select(
            func.coalesce(func.sum(TraceCode.scans), 0),
            func.min(TraceCode.first_scan_at),
            func.max(TraceCode.first_scan_at),
        ).where(TraceCode.product_id == product_id)
        row = (await self.session.execute(stmt)).one()
        return int(row[0] or 0), row[1], row[2]

    async def get_activities(self, limit: int = 9) -> list[tuple[TraceNode, str, str, str, str]]:
        stmt = (
            select(
                TraceNode,
                TraceProduct.name,
                TraceProduct.trace_code,
                TraceProduct.block_tx_hash,
                TraceProduct.batch_no,
            )
            .join(TraceProduct, TraceNode.product_id == TraceProduct.id)
            .order_by(TraceNode.time.desc())
            .limit(limit)
        )
        rows = (await self.session.execute(stmt)).all()
        return [(row[0], row[1], row[2], row[3], row[4]) for row in rows]

    async def stage_counts(self) -> dict[str, int]:
        stmt = select(TraceNode.stage, func.count(TraceNode.id)).group_by(TraceNode.stage)
        rows = (await self.session.execute(stmt)).all()
        return {row[0]: int(row[1]) for row in rows}

    async def category_counts(self) -> dict[str, int]:
        stmt = select(TraceProduct.category, func.count(TraceProduct.id)).group_by(
            TraceProduct.category
        )
        rows = (await self.session.execute(stmt)).all()
        return {row[0] or "其他": int(row[1]) for row in rows}

    async def count_products(self) -> int:
        return int((await self.session.execute(select(func.count(TraceProduct.id)))).scalar() or 0)

    async def count_nodes(self) -> int:
        return int((await self.session.execute(select(func.count(TraceNode.id)))).scalar() or 0)

    async def total_scans(self) -> int:
        stmt = select(func.coalesce(func.sum(TraceCode.scans), 0))
        return int((await self.session.execute(stmt)).scalar() or 0)
