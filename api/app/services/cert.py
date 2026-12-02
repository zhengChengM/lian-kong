from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import STAGE_KEYS
from app.core.exceptions import ConflictError, NotFoundError, ValidationError
from app.core.time import cert_status, today_local
from app.models.trace import TraceCertificate
from app.repositories.cert import CertRepository
from app.repositories.trace import TraceRepository
from app.schemas.admin import (
    CertCreateRequest,
    CertListStats,
    CertOut,
    CertPage,
)
from app.services.mappers import to_cert_out


class CertService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.cert_repo = CertRepository(session)
        self.trace_repo = TraceRepository(session)

    async def list_items(
        self,
        *,
        keyword: str | None = None,
        status: str | None = None,
        page: int = 1,
        page_size: int = 8,
    ) -> CertPage:
        items, total = await self.cert_repo.paginate(
            keyword=keyword, status=status, page=page, page_size=page_size
        )
        counts = await self.cert_repo.counts()
        return CertPage(
            items=[self._to_out(item) for item in items],
            total=total,
            page=page,
            page_size=page_size,
            stats=CertListStats(**counts),
        )

    async def create(self, payload: CertCreateRequest) -> CertOut:
        if payload.stage not in STAGE_KEYS:
            raise ValidationError("凭证所属环节不合法", code=42202)
        if await self.cert_repo.get_by_no(payload.no.strip()):
            raise ConflictError("证书编号已存在", code=40902)

        product = None
        if payload.product_code:
            product = await self.trace_repo.get_by_code(payload.product_code)
            if product is None:
                raise NotFoundError("关联商品不存在", code=40402)

        certificate = TraceCertificate(
            product_id=product.id if product else None,
            name=payload.name.strip(),
            issuer=payload.issuer.strip(),
            no=payload.no.strip(),
            issued_at=payload.issued_at or today_local(),
            expires_at=payload.expires_at,
            summary=payload.summary.strip()
            or "凭证信息已由平台运营人员录入，等待签发机构复核。",
            image=payload.image,
            entity=payload.entity.strip() or (product.entities[0].name if product and product.entities else "平台存证主体"),
            product_name=product.name if product else "—",
            stage=payload.stage,
        )
        try:
            await self.cert_repo.add(certificate)
            await self.session.commit()
        except IntegrityError as exc:
            await self.session.rollback()
            raise ConflictError("证书编号已存在", code=40902) from exc

        await self.session.refresh(certificate)
        return self._to_out(certificate)

    @staticmethod
    def _to_out(cert: TraceCertificate) -> CertOut:
        base = to_cert_out(cert)
        return CertOut(
            id=base.id,
            name=base.name,
            issuer=base.issuer,
            no=base.no,
            issued_at=base.issued_at,
            expires_at=base.expires_at,
            status=cert_status(base.expires_at),
            summary=base.summary,
            image=base.image,
            entity=cert.entity,
            product_name=cert.product_name,
            stage=cert.stage,
        )
