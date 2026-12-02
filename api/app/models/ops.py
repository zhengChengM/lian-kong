from datetime import date, datetime
from typing import Any

from sqlalchemy import Boolean, Date, DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.core.ids import new_id
from app.models.base import TimestampMixin


class Alert(Base, TimestampMixin):
    """平台风险预警（管理端顶部通知）。"""

    __tablename__ = "alerts"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: new_id("al"))
    title: Mapped[str] = mapped_column(String(128), nullable=False)
    desc: Mapped[str] = mapped_column(Text, default="", nullable=False)
    level: Mapped[str] = mapped_column(String(16), index=True, default="low", nullable=False)
    time: Mapped[datetime] = mapped_column(DateTime, index=True, nullable=False)
    handled: Mapped[bool] = mapped_column(Boolean, default=False, index=True, nullable=False)
    handled_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class Anomaly(Base, TimestampMixin):
    """异常扫码记录。"""

    __tablename__ = "anomalies"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: new_id("an"))
    code: Mapped[str] = mapped_column(String(32), index=True, nullable=False)
    product_name: Mapped[str] = mapped_column(String(128), default="", nullable=False)
    region: Mapped[str] = mapped_column(String(64), default="", nullable=False)
    scans: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    type: Mapped[str] = mapped_column(String(64), default="", nullable=False)
    level: Mapped[str] = mapped_column(String(16), index=True, default="low", nullable=False)
    time: Mapped[datetime] = mapped_column(DateTime, index=True, nullable=False)
    handled: Mapped[bool] = mapped_column(Boolean, default=False, index=True, nullable=False)
    handled_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class DailyStat(Base):
    """按天聚合的查询/扫码量，用于趋势图。"""

    __tablename__ = "daily_stats"

    stat_date: Mapped[date] = mapped_column(Date, primary_key=True)
    query_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    scan_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)


class RegionStat(Base):
    """按省份聚合的扫码量。"""

    __tablename__ = "region_stats"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: new_id("rg"))
    region: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    scans: Mapped[int] = mapped_column(Integer, default=0, nullable=False)


class ChannelStat(Base):
    """扫码渠道占比。"""

    __tablename__ = "channel_stats"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: new_id("ch"))
    channel: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    scans: Mapped[int] = mapped_column(Integer, default=0, nullable=False)


class HourlyStat(Base):
    """24 小时扫码分布。"""

    __tablename__ = "hourly_stats"

    hour: Mapped[int] = mapped_column(Integer, primary_key=True)
    scans: Mapped[int] = mapped_column(Integer, default=0, nullable=False)


class PlatformSetting(Base, TimestampMixin):
    """平台配置：单行记录（id 固定为 1）。"""

    __tablename__ = "platform_settings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, default=1)
    name: Mapped[str] = mapped_column(String(128), default="链控 · 全链路溯源平台", nullable=False)
    company: Mapped[str] = mapped_column(String(128), default="", nullable=False)
    hotline: Mapped[str] = mapped_column(String(32), default="", nullable=False)
    email: Mapped[str] = mapped_column(String(128), default="", nullable=False)
    retention_days: Mapped[str] = mapped_column(String(16), default="10", nullable=False)
    timezone: Mapped[str] = mapped_column(String(64), default="Asia/Shanghai", nullable=False)

    chain_name: Mapped[str] = mapped_column(String(64), default="长安链 · 溯源存证", nullable=False)
    consensus_nodes: Mapped[str] = mapped_column(String(32), default="12 / 12 在线", nullable=False)
    block_height: Mapped[str] = mapped_column(String(32), default="0", nullable=False)
    daily_proofs: Mapped[str] = mapped_column(String(32), default="0", nullable=False)
    avg_confirm_seconds: Mapped[str] = mapped_column(String(16), default="1.8", nullable=False)

    notifications: Mapped[dict[str, Any]] = mapped_column(default=dict, nullable=False)
    updated_by: Mapped[str] = mapped_column(String(64), default="system", nullable=False)

    def __init__(self, **kwargs: Any) -> None:
        kwargs.setdefault("id", 1)
        super().__init__(**kwargs)


__all__ = [
    "Alert",
    "Anomaly",
    "DailyStat",
    "RegionStat",
    "ChannelStat",
    "HourlyStat",
    "PlatformSetting",
]
