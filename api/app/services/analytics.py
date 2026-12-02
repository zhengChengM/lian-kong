from datetime import datetime, timedelta

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import SCAN_CHANNELS
from app.core.time import today_local
from app.repositories.analytics import AnalyticsRepository
from app.repositories.code import CodeRepository
from app.schemas.admin import (
    AnalyticsOut,
    AnomalyOut,
    ChannelOut,
    RegionShareOut,
    StatCardOut,
    TrendOut,
)
from app.services.series import build_series


class AnalyticsService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.analytics_repo = AnalyticsRepository(session)
        self.code_repo = CodeRepository(session)

    async def overview(self, range_key: str = "30d") -> AnalyticsOut:
        days = 7 if range_key == "7d" else 30
        end = today_local()
        start = end - timedelta(days=days - 1)
        stats = await self.analytics_repo.daily_range(start, end)
        labels, _, scans = build_series(stats, start, days)

        today_record = await self.analytics_repo.today_stat()
        today_scans = today_record.scan_count if today_record else 0
        code_counts = await self.code_repo.count_by_status()
        code_total = sum(code_counts.values())
        scanned = code_counts.get("scanned", 0)
        conversion = f"{scanned / code_total * 100:.1f}" if code_total else "0.0"

        since = datetime.combine(today_local() - timedelta(days=6), datetime.min.time())
        anomalies_7d = await self.analytics_repo.count_anomalies(since=since)
        region_count = await self.analytics_repo.count_regions()
        week_scans = scans[-7:]

        kpis = [
            StatCardOut(
                key="today_scans",
                label="今日扫码",
                value=f"{today_scans:,}",
                unit="次",
                delta="实时",
                hint="平台累计扫码",
                icon="scan",
                spark=week_scans,
            ),
            StatCardOut(
                key="conversion",
                label="扫码转化率",
                value=conversion,
                unit="%",
                delta=f"{scanned}/{code_total}",
                hint="已扫码码量占比",
                icon="trending",
                spark=week_scans,
            ),
            StatCardOut(
                key="anomalies",
                label="异常扫码",
                value=str(anomalies_7d),
                unit="条",
                delta="需处理",
                hint="全部异常记录",
                icon="alert",
                tone="danger",
                spark=[anomalies_7d] * 7,
            ),
            StatCardOut(
                key="regions",
                label="覆盖地区",
                value=str(region_count),
                unit="省",
                delta="持续拓展",
                hint="扫码来源省份",
                icon="pin",
                spark=[region_count] * 7,
            ),
        ]

        channels_rows = await self.analytics_repo.channels()
        channel_total = sum(item.scans for item in channels_rows) or 1
        color_map = dict(SCAN_CHANNELS)
        channels = [
            ChannelOut(
                label=item.channel,
                value=item.scans,
                percent=f"{round(item.scans / channel_total * 100)}",
                color=color_map.get(item.channel, "#75c3ac"),
            )
            for item in channels_rows
        ]

        hourly_rows = await self.analytics_repo.hourly()
        hourly_map = {item.hour: item.scans for item in hourly_rows}
        hourly = [hourly_map.get(hour, 0) for hour in range(24)]

        regions_rows = await self.analytics_repo.regions()
        max_region = max((item.scans for item in regions_rows), default=0)
        region_stats = [
            RegionShareOut(
                region=item.region,
                value=item.scans,
                ratio=round(item.scans / max_region * 100) if max_region else 0,
            )
            for item in regions_rows
        ]

        anomalies = [
            AnomalyOut.model_validate(item)
            for item in await self.analytics_repo.list_anomalies(limit=100)
        ]

        return AnalyticsOut(
            kpis=kpis,
            scan_trend=TrendOut(labels=labels, data=scans),
            channels=channels,
            hourly=hourly,
            region_stats=region_stats,
            anomalies=anomalies,
        )

    async def mark_anomaly(self, anomaly_id: str, handled: bool) -> AnomalyOut:
        from app.core.exceptions import NotFoundError
        from app.core.time import now_local

        anomaly = await self.analytics_repo.get(anomaly_id)
        if anomaly is None:
            raise NotFoundError("异常记录不存在", code=40405)
        anomaly.handled = handled
        anomaly.handled_at = now_local() if handled else None
        await self.session.commit()
        await self.session.refresh(anomaly)
        return AnomalyOut.model_validate(anomaly)
