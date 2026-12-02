from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.core.time import today_local
from app.repositories.entity import EntityRepository
from app.schemas.admin import (
    EntityDetailOut,
    EntityListStats,
    EntityOut,
    EntityPage,
    EntityProductOut,
)


class EntityService:
    def __init__(self, session: AsyncSession) -> None:
        self.entity_repo = EntityRepository(session)

    async def list_items(
        self,
        *,
        keyword: str | None = None,
        role: str | None = None,
        page: int = 1,
        page_size: int = 10,
    ) -> EntityPage:
        items, total = await self.entity_repo.paginate(
            keyword=keyword, role=role, page=page, page_size=page_size
        )
        stats = await self.entity_repo.stats(today_local().replace(day=1))
        return EntityPage(
            items=[EntityOut.model_validate(item) for item in items],
            total=total,
            page=page,
            page_size=page_size,
            stats=EntityListStats(**stats),
        )

    async def detail(self, entity_id: str) -> EntityDetailOut:
        entity = await self.entity_repo.get_with_products(entity_id)
        if entity is None:
            raise NotFoundError("主体不存在", code=40403)
        return EntityDetailOut(
            entity=EntityOut.model_validate(entity),
            products=[
                EntityProductOut(
                    trace_code=product.trace_code,
                    name=product.name,
                    brand=product.brand,
                    category=product.category,
                    thumb=product.thumb,
                )
                for product in (entity.products or [])
            ],
        )
