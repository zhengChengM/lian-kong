from __future__ import annotations

from datetime import datetime

from app.core.time import cert_status
from app.models.trace import Entity, TraceCertificate, TraceNode, TraceProduct
from app.schemas.trace import (
    BlockProofOut,
    MetricOut,
    TraceCertOut,
    TraceCompanyOut,
    TraceNodeOut,
    TraceProductOut,
    TraceStatsOut,
)


def to_node_out(node: TraceNode) -> TraceNodeOut:
    return TraceNodeOut(
        id=node.id,
        stage=node.stage,
        title=node.title,
        org=node.org,
        time=node.time,
        location=node.location,
        address=node.address,
        operator=node.operator,
        description=node.description,
        metrics=[MetricOut(**item) for item in (node.metrics or [])],
        images=list(node.images or []),
        batch_no=node.batch_no,
        cert_ids=list(node.cert_ids or []),
        status=node.status,
    )


def to_cert_out(cert: TraceCertificate) -> TraceCertOut:
    return TraceCertOut(
        id=cert.id,
        name=cert.name,
        issuer=cert.issuer,
        no=cert.no,
        issued_at=cert.issued_at,
        expires_at=cert.expires_at,
        status=cert_status(cert.expires_at),
        summary=cert.summary,
        image=cert.image,
    )


def to_company_out(entity: Entity) -> TraceCompanyOut:
    return TraceCompanyOut(
        id=entity.id,
        name=entity.name,
        role=entity.role,
        stage=entity.stage,
        credit_code=entity.credit_code,
        address=entity.address,
        contact=entity.contact,
        phone=entity.phone,
        tags=list(entity.tags or []),
        verified=entity.verified,
    )


def _fmt_minute(value: datetime | None) -> str:
    return value.strftime("%Y-%m-%d %H:%M") if value else ""


def to_product_out(
    product: TraceProduct,
    *,
    scan_count: int = 0,
    first_scan_at: datetime | None = None,
    last_scan_at: datetime | None = None,
) -> TraceProductOut:
    nodes = list(product.nodes or [])
    duration_days = product.duration_days
    if duration_days <= 0 and nodes:
        duration_days = max((nodes[-1].time.date() - nodes[0].time.date()).days, 0)

    return TraceProductOut(
        trace_code=product.trace_code,
        name=product.name,
        brand=product.brand,
        spec=product.spec,
        category=product.category,
        thumb=product.thumb,
        batch_no=product.batch_no,
        production_date=product.production_date,
        expiry_date=product.expiry_date,
        shelf_life=product.shelf_life,
        origin=product.origin,
        price=product.price,
        summary=[MetricOut(**item) for item in (product.summary or [])],
        nodes=[to_node_out(node) for node in nodes],
        certs=[to_cert_out(cert) for cert in (product.certificates or [])],
        companies=[to_company_out(entity) for entity in (product.entities or [])],
        block=BlockProofOut(
            chain=product.block_chain,
            tx_hash=product.block_tx_hash,
            height=product.block_height,
            time=product.block_time or product.created_at,
        ),
        stats=TraceStatsOut(
            node_count=len(nodes),
            duration_days=duration_days,
            distance_km=product.distance_km,
            scan_count=scan_count,
            first_scan_at=_fmt_minute(first_scan_at),
            last_scan_at=_fmt_minute(last_scan_at),
        ),
    )
