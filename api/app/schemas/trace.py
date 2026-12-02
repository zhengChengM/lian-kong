from datetime import date

from app.schemas.common import APIModel, MinuteTime, SecondTime


class MetricOut(APIModel):
    label: str
    value: str
    unit: str | None = None
    tone: str | None = None


class TraceNodeOut(APIModel):
    id: str
    stage: str
    title: str
    org: str
    time: MinuteTime
    location: str
    address: str
    operator: str | None = None
    description: str
    metrics: list[MetricOut] = []
    images: list[str] = []
    batch_no: str | None = None
    cert_ids: list[str] = []
    status: str | None = None


class TraceCertOut(APIModel):
    id: str
    name: str
    issuer: str
    no: str
    issued_at: date
    expires_at: date
    status: str
    summary: str
    image: str | None = None


class TraceCompanyOut(APIModel):
    id: str
    name: str
    role: str
    stage: str
    credit_code: str
    address: str
    contact: str
    phone: str
    tags: list[str] = []
    verified: bool = False


class BlockProofOut(APIModel):
    chain: str
    tx_hash: str
    height: str
    time: SecondTime


class TraceStatsOut(APIModel):
    node_count: int
    duration_days: int
    distance_km: int
    scan_count: int
    first_scan_at: str
    last_scan_at: str


class TraceProductOut(APIModel):
    trace_code: str
    name: str
    brand: str
    spec: str
    category: str
    thumb: str
    batch_no: str
    production_date: date
    expiry_date: date
    shelf_life: str
    origin: str
    price: str
    summary: list[MetricOut] = []
    nodes: list[TraceNodeOut] = []
    certs: list[TraceCertOut] = []
    companies: list[TraceCompanyOut] = []
    block: BlockProofOut
    stats: TraceStatsOut


class SampleCodeOut(APIModel):
    code: str
    name: str
    category: str


class PlatformStatOut(APIModel):
    label: str
    value: str
    unit: str
    delta: str
    hint: str
    tone: str | None = None
