from datetime import timedelta

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import CATEGORY_COLORS, STAGES
from app.core.time import now_local, today_local
from app.repositories.alert import AlertRepository
from app.repositories.analytics import AnalyticsRepository
from app.repositories.batch import BatchRepository
from app.repositories.cert import CertRepository
from app.repositories.entity import EntityRepository
from app.repositories.settings import SettingsRepository
from app.repositories.trace import TraceRepository
from app.schemas.admin import (
    ActivityOut,
    AlertOut,
    DashboardOut,
    NetworkItemOut,
    PendingTaskOut,
    RegionShareOut,
    ShareItemOut,
    StatCardOut,
    TrendOut,
)
from app.services.series import build_series


class DashboardService:
    def __init__(self, session: AsyncSession) -> None:
        self.entity_repo = EntityRepository(session)
        self.analytics_repo = AnalyticsRepository(session)
        self.trace_repo = TraceRepository(session)
        self.batch_repo = BatchRepository(session)
        self.cert_repo = CertRepository(session)
        self.alert_repo = AlertRepository(session)
        self.settings_repo = SettingsRepository(session)

    async def overview(self, range_key: str = "7d") -> DashboardOut:
        days = 7 if range_key == "7d" else 30
        end = today_local()
        start = end - timedelta(days=days - 1)
        stats = await self.analytics_repo.daily_range(start, end)
        labels, queries, scans = build_series(stats, start, days)

        recent_start = end - timedelta(days=13)
        recent_stats = await self.analytics_repo.daily_range(recent_start, end)
        _, recent_queries, recent_scans = build_series(recent_stats, recent_start, 14)
        growth = self._growth(recent_queries)
        query_spark = recent_queries[-7:]
        scan_spark = recent_scans[-7:]

        month_start = end.replace(day=1)
        entity_stats = await self.entity_repo.stats(month_start)
        total_queries = await self.analytics_repo.total_queries()
        unhandled_alerts = await self.alert_repo.count_unhandled()
        pending_anomalies = await self.analytics_repo.count_unhandled_anomalies()
        anomalies_24h = await self.analytics_repo.count_anomalies(
            since=now_local() - timedelta(hours=24)
        )
        batch_counts = await self.batch_repo.count_by_status()
        cert_counts = await self.cert_repo.counts()
        stage_counts = await self.trace_repo.stage_counts()
        category_counts = await self.trace_repo.category_counts()

        kpis = [
            StatCardOut(
                key="entities",
                label="接入主体",
                value=f"{entity_stats['total']:,}",
                unit="家",
                delta=f"+{entity_stats['monthly_new']}",
                hint="较上月新增",
                icon="users",
                spark=[max(entity_stats["total"] - 6 + index, 0) for index in range(7)],
            ),
            StatCardOut(
                key="queries",
                label="累计溯源查询",
                value=f"{total_queries / 10000:.1f}",
                unit="万次",
                delta=growth,
                hint="环比增长",
                icon="scan",
                spark=query_spark,
            ),
            StatCardOut(
                key="chain",
                label="上链存证率",
                value="100",
                unit="%",
                delta="全量上链",
                hint="实时存证",
                icon="link",
                spark=[100] * 7,
            ),
            StatCardOut(
                key="alerts",
                label="异常扫码预警",
                value=str(anomalies_24h),
                unit="条",
                delta=f"{pending_anomalies} 条待处理",
                hint="近 24 小时",
                tone="danger",
                icon="alert",
                spark=[unhandled_alerts] * 7,
            ),
        ]

        stage_items = [
            ShareItemOut(
                label=label,
                value=stage_counts.get(key, 0),
                unit="节点",
                color=color,
            )
            for key, label, color in STAGES
        ]
        stage_share = stage_items

        category_share = self._category_share(category_counts)

        regions = await self.analytics_repo.regions()
        max_region = max((item.scans for item in regions), default=0)
        region_stats = [
            RegionShareOut(
                region=item.region,
                value=item.scans,
                ratio=round(item.scans / max_region * 100) if max_region else 0,
            )
            for item in regions
        ]

        activities_rows = await self.trace_repo.get_activities(9)
        activities = [
            ActivityOut(
                id=f"{trace_code}-{node.id}",
                product_name=product_name,
                batch_no=node.batch_no or batch_no,
                stage=node.stage,
                title=node.title,
                org=node.org,
                time=node.time,
                tx_hash=tx_hash,
            )
            for node, product_name, trace_code, tx_hash, batch_no in activities_rows
        ]

        alerts = [
            AlertOut.model_validate(item)
            for item in await self.alert_repo.list_latest(5)
        ]

        pending_tasks = [
            PendingTaskOut(
                label="待复核批次",
                value=batch_counts.get("risk", 0),
                unit="个",
                trend="需质检确认",
            ),
            PendingTaskOut(
                label="待审核主体",
                value=entity_stats["pending"],
                unit="家",
                trend="工商信息核验中",
            ),
            PendingTaskOut(
                label="即将到期凭证",
                value=cert_counts["expiring"],
                unit="张",
                trend="30 天内需续期",
            ),
        ]

        settings = await self.settings_repo.get_current()
        network = [
            NetworkItemOut(
                label="存证网络",
                value=settings.chain_name if settings else "长安链 · 溯源存证",
            ),
            NetworkItemOut(
                label="共识节点",
                value=settings.consensus_nodes if settings else "12 / 12 在线",
            ),
            NetworkItemOut(
                label="区块高度",
                value=settings.block_height if settings else "0",
                mono=True,
            ),
            NetworkItemOut(
                label="今日存证",
                value=f"{settings.daily_proofs if settings else '0'} 笔",
                mono=True,
            ),
            NetworkItemOut(
                label="平均确认",
                value=f"{settings.avg_confirm_seconds if settings else '1.8'} s",
                mono=True,
            ),
        ]

        return DashboardOut(
            kpis=kpis,
            sparks=[query_spark, query_spark, [100] * 7, scan_spark],
            query_trend=TrendOut(labels=labels, data=queries),
            scan_trend=TrendOut(labels=labels, data=scans),
            stage_share=stage_share,
            category_share=category_share,
            region_stats=region_stats,
            activities=activities,
            alerts=alerts,
            pending_tasks=pending_tasks,
            network=network,
        )

    @staticmethod
    def _growth(values: list[int]) -> str:
        if len(values) < 14:
            return "—"
        previous = sum(values[:7])
        current = sum(values[7:])
        if previous <= 0:
            return "—"
        return f"{(current - previous) / previous * 100:+.1f}%"

    @staticmethod
    def _category_share(counts: dict[str, int]) -> list[ShareItemOut]:
        total = sum(counts.values())
        if total <= 0:
            return []
        ordered = sorted(counts.items(), key=lambda item: item[1], reverse=True)[:5]
        values = [round(value / total * 100) for _, value in ordered]
        if values:
            values[0] += 100 - sum(values)
        return [
            ShareItemOut(
                label=label,
                value=values[index],
                unit="%",
                color=CATEGORY_COLORS[index % len(CATEGORY_COLORS)],
            )
            for index, (label, _) in enumerate(ordered)
        ]
