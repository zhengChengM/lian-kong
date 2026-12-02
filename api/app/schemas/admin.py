from datetime import date, datetime

from pydantic import Field

from app.schemas.common import APIModel, MinuteTime
from app.schemas.trace import TraceProductOut


class BatchOut(APIModel):
    id: str
    batch_no: str
    product_name: str
    product_code: str
    brand: str
    category: str
    specification: str
    thumb: str
    production_date: date
    expiry_date: date
    quantity: int
    unit: str
    progress: int
    current_node: str
    status: str
    updated_at: MinuteTime


class CodeOut(APIModel):
    code: str
    product_name: str
    product_code: str
    batch_no: str
    status: str
    scans: int
    first_scan_at: str = ""
    created_at: MinuteTime


class EntityOut(APIModel):
    id: str
    name: str
    role: str
    stage: str
    credit_code: str
    address: str
    contact: str
    phone: str
    tags: list[str] = []
    verified: bool
    product_count: int
    joined_at: date


class EntityProductOut(APIModel):
    trace_code: str
    name: str
    brand: str
    category: str
    thumb: str


class EntityDetailOut(APIModel):
    entity: EntityOut
    products: list[EntityProductOut] = []


class CertOut(APIModel):
    id: str
    name: str
    issuer: str
    no: str
    issued_at: date
    expires_at: date
    status: str
    summary: str
    image: str | None = None
    entity: str
    product_name: str
    stage: str


class AlertOut(APIModel):
    id: str
    title: str
    desc: str
    level: str
    time: MinuteTime
    handled: bool


class AnomalyOut(APIModel):
    id: str
    code: str
    product_name: str
    region: str
    scans: int
    type: str
    level: str
    time: MinuteTime
    handled: bool


class StatCardOut(APIModel):
    key: str = ""
    label: str
    value: str
    unit: str = ""
    delta: str = ""
    hint: str = ""
    tone: str | None = None
    icon: str | None = None
    spark: list[int] = []


class TrendOut(APIModel):
    labels: list[str]
    data: list[int]


class ShareItemOut(APIModel):
    label: str
    value: int
    unit: str = ""
    color: str


class RegionShareOut(APIModel):
    region: str
    value: int
    ratio: int


class ActivityOut(APIModel):
    id: str
    product_name: str
    batch_no: str
    stage: str
    title: str
    org: str
    time: MinuteTime
    tx_hash: str


class PendingTaskOut(APIModel):
    label: str
    value: int
    unit: str
    trend: str


class NetworkItemOut(APIModel):
    label: str
    value: str
    mono: bool = False


class DashboardOut(APIModel):
    kpis: list[StatCardOut]
    sparks: list[list[int]]
    query_trend: TrendOut
    scan_trend: TrendOut
    stage_share: list[ShareItemOut]
    category_share: list[ShareItemOut]
    region_stats: list[RegionShareOut]
    activities: list[ActivityOut]
    alerts: list[AlertOut]
    pending_tasks: list[PendingTaskOut]
    network: list[NetworkItemOut]


class ChannelOut(APIModel):
    label: str
    value: int
    percent: str
    color: str


class AnalyticsOut(APIModel):
    kpis: list[StatCardOut]
    scan_trend: TrendOut
    channels: list[ChannelOut]
    hourly: list[int]
    region_stats: list[RegionShareOut]
    anomalies: list[AnomalyOut]


class BatchListStats(APIModel):
    total: int
    active: int
    risk: int
    done: int
    pending: int


class CodeListStats(APIModel):
    total: int
    idle: int
    active: int
    scanned: int
    risk: int


class CertListStats(APIModel):
    total: int
    valid: int
    expiring: int
    expired: int


class EntityListStats(APIModel):
    total: int
    verified: int
    pending: int
    monthly_new: int


class CodeGenerateRequest(APIModel):
    product_code: str = Field(min_length=6, max_length=32)
    count: int = Field(default=100, ge=1, le=2000)


class CertCreateRequest(APIModel):
    name: str = Field(min_length=1, max_length=128)
    issuer: str = Field(min_length=1, max_length=128)
    no: str = Field(min_length=1, max_length=64)
    expires_at: date
    issued_at: date | None = None
    summary: str = ""
    entity: str = ""
    product_code: str | None = None
    stage: str = "manufacture"
    image: str | None = None


class HandledRequest(APIModel):
    handled: bool = True


class SettingsOut(APIModel):
    name: str
    company: str
    hotline: str
    email: str
    retention: str
    timezone: str
    notifications: dict[str, bool]
    chain_name: str
    consensus_nodes: str
    block_height: str
    daily_proofs: str
    avg_confirm_seconds: str
    updated_at: MinuteTime


class SettingsUpdateRequest(APIModel):
    name: str | None = None
    company: str | None = None
    hotline: str | None = None
    email: str | None = None
    retention: str | None = None
    timezone: str | None = None
    notifications: dict[str, bool] | None = None
    chain_name: str | None = None
    consensus_nodes: str | None = None
    block_height: str | None = None
    daily_proofs: str | None = None
    avg_confirm_seconds: str | None = None


class BatchPage(APIModel):
    items: list[BatchOut]
    total: int
    page: int
    page_size: int
    stats: BatchListStats
    categories: list[str] = []


class CodePage(APIModel):
    items: list[CodeOut]
    total: int
    page: int
    page_size: int
    stats: CodeListStats


class CertPage(APIModel):
    items: list[CertOut]
    total: int
    page: int
    page_size: int
    stats: CertListStats


class EntityPage(APIModel):
    items: list[EntityOut]
    total: int
    page: int
    page_size: int
    stats: EntityListStats


__all__ = [
    "ActivityOut",
    "AlertOut",
    "AnalyticsOut",
    "AnomalyOut",
    "BatchListStats",
    "BatchOut",
    "BatchPage",
    "CertCreateRequest",
    "CertListStats",
    "CertOut",
    "CertPage",
    "ChannelOut",
    "CodeGenerateRequest",
    "CodeListStats",
    "CodeOut",
    "CodePage",
    "DashboardOut",
    "EntityDetailOut",
    "EntityListStats",
    "EntityOut",
    "EntityPage",
    "EntityProductOut",
    "HandledRequest",
    "NetworkItemOut",
    "PendingTaskOut",
    "RegionShareOut",
    "SettingsOut",
    "SettingsUpdateRequest",
    "ShareItemOut",
    "StatCardOut",
    "TraceProductOut",
    "TrendOut",
]
