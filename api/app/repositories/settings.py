from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ops import PlatformSetting
from app.repositories.base import BaseRepository


class SettingsRepository(BaseRepository[PlatformSetting]):
    model = PlatformSetting

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)

    async def get_current(self) -> PlatformSetting | None:
        stmt = select(PlatformSetting).order_by(PlatformSetting.id.asc()).limit(1)
        return (await self.session.execute(stmt)).scalar_one_or_none()
