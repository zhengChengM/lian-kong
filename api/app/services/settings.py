from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ops import PlatformSetting
from app.repositories.settings import SettingsRepository
from app.schemas.admin import SettingsOut, SettingsUpdateRequest


DEFAULT_NOTIFICATIONS = {
    "risk": True,
    "expire": True,
    "weekly": False,
    "audit": True,
}


class SettingsService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.settings_repo = SettingsRepository(session)

    async def get(self) -> SettingsOut:
        return self._to_out(await self._get_or_create())

    async def update(self, payload: SettingsUpdateRequest) -> SettingsOut:
        setting = await self._get_or_create()
        data = payload.model_dump(exclude_unset=True)

        field_map = {
            "name": "name",
            "company": "company",
            "hotline": "hotline",
            "email": "email",
            "retention": "retention_days",
            "timezone": "timezone",
            "chain_name": "chain_name",
            "consensus_nodes": "consensus_nodes",
            "block_height": "block_height",
            "daily_proofs": "daily_proofs",
            "avg_confirm_seconds": "avg_confirm_seconds",
        }
        for source, target in field_map.items():
            if source in data and data[source] is not None:
                setattr(setting, target, data[source])

        if data.get("notifications") is not None:
            setting.notifications = {**(setting.notifications or {}), **data["notifications"]}

        await self.session.commit()
        await self.session.refresh(setting)
        return self._to_out(setting)

    async def _get_or_create(self) -> PlatformSetting:
        setting = await self.settings_repo.get_current()
        if setting is None:
            setting = PlatformSetting(
                name="链控 · 全链路溯源平台",
                company="链控数字科技有限公司",
                hotline="400-800-1288",
                email="trace@liankong.cn",
                retention_days="10",
                timezone="Asia/Shanghai",
                notifications=dict(DEFAULT_NOTIFICATIONS),
            )
            await self.settings_repo.add(setting)
            await self.session.commit()
            await self.session.refresh(setting)
        return setting

    @staticmethod
    def _to_out(setting: PlatformSetting) -> SettingsOut:
        return SettingsOut(
            name=setting.name,
            company=setting.company,
            hotline=setting.hotline,
            email=setting.email,
            retention=setting.retention_days,
            timezone=setting.timezone,
            notifications=dict(setting.notifications or DEFAULT_NOTIFICATIONS),
            chain_name=setting.chain_name,
            consensus_nodes=setting.consensus_nodes,
            block_height=setting.block_height,
            daily_proofs=setting.daily_proofs,
            avg_confirm_seconds=setting.avg_confirm_seconds,
            updated_at=setting.updated_at,
        )
