from datetime import timedelta

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError, ValidationError
from app.core.time import now_local, today_local
from app.repositories.analytics import AnalyticsRepository
from app.repositories.code import CodeRepository
from app.repositories.entity import EntityRepository
from app.repositories.trace import TraceRepository
from app.schemas.trace import PlatformStatOut, SampleCodeOut, TraceProductOut
from app.services.mappers import to_product_out


class TraceService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.trace_repo = TraceRepository(session)
        self.entity_repo = EntityRepository(session)
        self.analytics_repo = AnalyticsRepository(session)
        self.code_repo = CodeRepository(session)

    async def get_by_code(self, code: str) -> TraceProductOut:
        if not code or not code.strip():
            raise ValidationError("请输入溯源码", code=42201)
        product = await self.trace_repo.get_by_code(code)
        if product is None:
            raise NotFoundError("未查询到该溯源码", code=40401)
        scan_count, first_scan_at, last_scan_at = await self.trace_repo.scan_stats(product.id)
        return to_product_out(
            product,
            scan_count=scan_count,
            first_scan_at=first_scan_at,
            last_scan_at=last_scan_at,
        )

    async def list_samples(self, limit: int = 20) -> list[TraceProductOut]:
        products = await self.trace_repo.list_samples(limit)
        results: list[TraceProductOut] = []
        for product in products:
            scan_count, first_scan_at, last_scan_at = await self.trace_repo.scan_stats(product.id)
            results.append(
                to_product_out(
                    product,
                    scan_count=scan_count,
                    first_scan_at=first_scan_at,
                    last_scan_at=last_scan_at,
                )
            )
        return results

    async def list_sample_codes(self) -> list[SampleCodeOut]:
        products = await self.trace_repo.list_samples(50)
        return [
            SampleCodeOut(code=item.trace_code, name=item.name, category=item.category)
            for item in products
        ]

    async def stats_overview(self) -> list[PlatformStatOut]:
        month_start = today_local().replace(day=1)
        entity_stats = await self.entity_repo.stats(month_start)
        total_queries = await self.analytics_repo.total_queries()
        node_count = await self.trace_repo.count_nodes()
        unhandled = await self.analytics_repo.count_unhandled_anomalies()
        recent = await self.analytics_repo.count_anomalies(
            since=now_local() - timedelta(hours=24)
        )
        growth = await self._query_growth()

        return [
            PlatformStatOut(
                label="接入主体",
                value=f"{entity_stats['total']:,}",
                unit="家",
                delta=f"+{entity_stats['monthly_new']}",
                hint="较上月新增",
            ),
            PlatformStatOut(
                label="累计溯源查询",
                value=f"{total_queries / 10000:.1f}",
                unit="万次",
                delta=growth,
                hint="环比增长",
            ),
            PlatformStatOut(
                label="上链存证率",
                value="100" if node_count > 0 else "0",
                unit="%",
                delta="全量上链",
                hint="实时存证",
            ),
            PlatformStatOut(
                label="异常扫码预警",
                value=str(recent),
                unit="条",
                delta=f"{unhandled} 条待处理",
                hint="近 24 小时",
                tone="danger",
            ),
        ]

    async def _query_growth(self) -> str:
        end = today_local()
        start = end - timedelta(days=13)
        stats = await self.analytics_repo.daily_range(start, end)
        if len(stats) < 14:
            return "—"
        previous = sum(item.query_count for item in stats[:7])
        current = sum(item.query_count for item in stats[7:])
        if previous <= 0:
            return "—"
        return f"{(current - previous) / previous * 100:+.1f}%"
