from datetime import date, datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from app.core.config import get_settings


def _tz():
    try:
        return ZoneInfo(get_settings().timezone)
    except ZoneInfoNotFoundError:
        # Windows 等环境未安装 tzdata 时退回系统本地时区，避免服务启动失败
        return None


def now_local() -> datetime:
    """当前业务时区时间（去除 tzinfo，便于跨数据库存取）。"""
    return datetime.now(_tz()).replace(tzinfo=None, microsecond=0)


def today_local() -> date:
    return now_local().date()


def cert_status(expires_at: date, warn_days: int = 30) -> str:
    """根据到期日计算凭证状态，规则与前端保持一致。"""
    days = (expires_at - today_local()).days
    if days < 0:
        return "expired"
    if days <= warn_days:
        return "expiring"
    return "valid"
