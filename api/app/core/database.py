import asyncio
import logging
import time
from pathlib import Path
from typing import Any, AsyncIterator

from sqlalchemy import JSON, MetaData, text
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.pool import NullPool

from app.core.config import get_settings

settings = get_settings()
DATABASE_URL = settings.normalized_database_url()
logger = logging.getLogger("liankong.database")

_driver_name = make_url(DATABASE_URL).drivername
_is_sqlite = _driver_name.startswith("sqlite")
_is_asyncpg = _driver_name in {"postgresql+asyncpg", "postgres+asyncpg"}
_is_aiomysql = _driver_name in {"mysql+aiomysql", "mysql+asyncmy", "mariadb+aiomysql"}

if _is_sqlite:
    # 从 URL 中提取文件路径并确保目录存在
    raw_path = DATABASE_URL.split("///", 1)[-1].split("?", 1)[0]
    if raw_path and raw_path != ":memory:":
        Path(raw_path).expanduser().parent.mkdir(parents=True, exist_ok=True)

connect_args: dict[str, Any] = {}
if _is_sqlite:
    connect_args = {
        "check_same_thread": False,
        "timeout": settings.db_connect_timeout,
    }
elif _is_asyncpg:
    connect_args = {"timeout": settings.db_connect_timeout}
elif _is_aiomysql:
    connect_args = {"connect_timeout": settings.db_connect_timeout}

engine_kwargs: dict[str, Any] = {
    "echo": settings.db_echo,
    "pool_pre_ping": True,
}
if connect_args:
    engine_kwargs["connect_args"] = connect_args

if _is_sqlite:
    # SQLite 并发写入能力有限，使用 NullPool 避免长连接持有
    engine_kwargs["poolclass"] = NullPool
else:
    engine_kwargs.update(
        pool_size=settings.db_pool_size,
        max_overflow=settings.db_max_overflow,
        pool_timeout=settings.db_pool_timeout,
        pool_recycle=settings.db_pool_recycle,
        pool_use_lifo=settings.db_pool_use_lifo,
    )

engine = create_async_engine(DATABASE_URL, **engine_kwargs)
SessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False, autoflush=False)


def _masked_target() -> str:
    """打印数据库目标时隐藏账号密码。"""
    try:
        url = make_url(DATABASE_URL)
    except Exception:
        return "unknown"
    if url.get_backend_name() == "sqlite":
        return f"sqlite:///{url.database}"
    port = f":{url.port}" if url.port else ""
    return f"{url.drivername}://{url.host or ''}{port}/{url.database or ''}"


def _pool_summary() -> str:
    if _is_sqlite:
        return "NullPool"
    return (
        f"{type(engine.pool).__name__}(size={settings.db_pool_size}, "
        f"max_overflow={settings.db_max_overflow}, timeout={settings.db_pool_timeout}s, "
        f"recycle={settings.db_pool_recycle}s, lifo={settings.db_pool_use_lifo})"
    )


def _log_runtime_warnings() -> None:
    if settings.app_env.lower() not in {"prod", "production"}:
        return
    if _is_sqlite:
        logger.warning(
            "当前 APP_ENV=%s 但数据库为 SQLite，SQLite 不适合生产环境，请切换 PostgreSQL/MySQL",
            settings.app_env,
        )
    if settings.auto_create_tables:
        logger.warning("生产环境建议设置 AUTO_CREATE_TABLES=false，并使用 alembic upgrade head")
    if settings.seed_on_startup:
        logger.warning("生产环境建议设置 SEED_ON_STARTUP=false，避免写入演示数据")


async def check_database_connection() -> None:
    """启动自检：带重试地执行 SELECT 1，失败则终止服务启动。"""
    if not settings.db_startup_check:
        logger.info("已跳过数据库启动自检（DB_STARTUP_CHECK=false）")
        return

    logger.info("数据库启动自检开始：target=%s pool=%s", _masked_target(), _pool_summary())
    retries = settings.db_startup_check_retries
    for attempt in range(1, retries + 1):
        started = time.perf_counter()
        try:
            async with engine.connect() as connection:
                await connection.execute(text("SELECT 1"))
            cost = (time.perf_counter() - started) * 1000
            logger.info(
                "数据库启动自检通过：dialect=%s version=%s cost=%.0fms",
                engine.dialect.name,
                engine.dialect.server_version_info,
                cost,
            )
            status = getattr(engine.pool, "status", None)
            if not _is_sqlite and status is not None:
                logger.info("连接池状态：%s", str(status()).replace("\n", " "))
            _log_runtime_warnings()
            return
        except Exception as exc:
            logger.warning("数据库启动自检失败（第 %s/%s 次）：%s", attempt, retries, exc)
            if attempt >= retries:
                logger.error("数据库连接不可用，服务启动终止")
                raise RuntimeError("数据库连接自检失败，服务启动终止") from exc
            await asyncio.sleep(settings.db_startup_check_interval)


NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    """所有 ORM 模型的基类，统一约束命名，方便迁移到其他数据库。"""

    metadata = MetaData(naming_convention=NAMING_CONVENTION)
    type_annotation_map = {
        dict[str, Any]: JSON,
        list[str]: JSON,
        list[dict[str, Any]]: JSON,
    }


async def get_session() -> AsyncIterator[AsyncSession]:
    """FastAPI 依赖：每个请求一个会话。"""
    async with SessionLocal() as session:
        yield session
