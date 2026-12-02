from datetime import datetime

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, NotFoundError
from app.core.time import now_local
from app.models.code import TraceCode
from app.repositories.code import CodeRepository
from app.repositories.trace import TraceRepository
from app.schemas.admin import CodeGenerateRequest, CodeListStats, CodeOut, CodePage


class CodeService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.code_repo = CodeRepository(session)
        self.trace_repo = TraceRepository(session)

    async def list_items(
        self,
        *,
        keyword: str | None = None,
        product_code: str | None = None,
        status: str | None = None,
        page: int = 1,
        page_size: int = 10,
    ) -> CodePage:
        items, total = await self.code_repo.paginate(
            keyword=keyword,
            product_code=product_code,
            status=status,
            page=page,
            page_size=page_size,
        )
        counts = await self.code_repo.count_by_status()
        return CodePage(
            items=[self._to_out(item) for item in items],
            total=total,
            page=page,
            page_size=page_size,
            stats=CodeListStats(
                total=sum(counts.values()),
                idle=counts.get("idle", 0),
                active=counts.get("active", 0),
                scanned=counts.get("scanned", 0),
                risk=counts.get("risk", 0),
            ),
        )

    async def generate(self, payload: CodeGenerateRequest) -> list[CodeOut]:
        product = await self.trace_repo.get_by_code(payload.product_code)
        if product is None:
            raise NotFoundError("关联商品不存在，无法生成溯源码", code=40402)

        trace_code = product.trace_code.strip().upper()
        prefix = trace_code[:10]
        suffix = trace_code[10:]

        existing = await self.code_repo.list_codes_with_prefix(prefix)
        serials = [
            int(code[len(prefix) :])
            for code in existing
            if code[len(prefix) :].isdigit()
        ]
        base = int(suffix) if suffix.isdigit() else 0
        serial = max([base, *serials], default=base)

        created_at = now_local()
        items: list[TraceCode] = []
        for index in range(payload.count):
            serial += 1
            code = f"{prefix}{serial:06d}"
            items.append(
                TraceCode(
                    code=code,
                    product_id=product.id,
                    product_code=trace_code,
                    product_name=product.name,
                    batch_no=product.batch_no,
                    status="idle",
                    scans=0,
                    created_at=created_at,
                )
            )

        try:
            await self.code_repo.add_many(items)
            await self.session.commit()
        except IntegrityError as exc:
            await self.session.rollback()
            raise ConflictError("溯源码生成冲突，请重试", code=40901) from exc

        return [self._to_out(item) for item in items]

    @staticmethod
    def _to_out(item: TraceCode) -> CodeOut:
        return CodeOut(
            code=item.code,
            product_name=item.product_name,
            product_code=item.product_code,
            batch_no=item.batch_no,
            status=item.status,
            scans=item.scans,
            first_scan_at=item.first_scan_at.strftime("%Y-%m-%d %H:%M")
            if isinstance(item.first_scan_at, datetime)
            else "",
            created_at=item.created_at,
        )
