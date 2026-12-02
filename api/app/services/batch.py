from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.batch import BatchRepository
from app.schemas.admin import BatchListStats, BatchOut, BatchPage


class BatchService:
    def __init__(self, session: AsyncSession) -> None:
        self.batch_repo = BatchRepository(session)

    async def list_items(
        self,
        *,
        keyword: str | None = None,
        category: str | None = None,
        status: str | None = None,
        page: int = 1,
        page_size: int = 8,
    ) -> BatchPage:
        items, total = await self.batch_repo.paginate(
            keyword=keyword,
            category=category,
            status=status,
            page=page,
            page_size=page_size,
        )
        counts = await self.batch_repo.count_by_status()
        categories = await self.batch_repo.list_categories()
        return BatchPage(
            items=[BatchOut.model_validate(item) for item in items],
            total=total,
            page=page,
            page_size=page_size,
            stats=BatchListStats(
                total=sum(counts.values()),
                active=counts.get("active", 0),
                risk=counts.get("risk", 0),
                done=counts.get("done", 0),
                pending=counts.get("pending", 0),
            ),
            categories=categories,
        )
