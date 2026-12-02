"""集中导入所有模型，确保 Base.metadata 完整（建表 / Alembic 自动迁移依赖）。"""

from app.models.batch import Batch
from app.models.code import TraceCode
from app.models.ops import (
    Alert,
    Anomaly,
    ChannelStat,
    DailyStat,
    HourlyStat,
    PlatformSetting,
    RegionStat,
)
from app.models.trace import (
    Entity,
    TraceCertificate,
    TraceNode,
    TraceProduct,
    product_entities,
)

__all__ = [
    "Batch",
    "TraceCode",
    "Alert",
    "Anomaly",
    "ChannelStat",
    "DailyStat",
    "HourlyStat",
    "PlatformSetting",
    "RegionStat",
    "Entity",
    "TraceCertificate",
    "TraceNode",
    "TraceProduct",
    "product_entities",
]
