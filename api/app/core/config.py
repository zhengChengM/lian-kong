from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """应用配置：全部支持 .env / 环境变量覆盖。"""

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "链控 · 全链路溯源 API"
    app_env: str = "dev"
    api_prefix: str = "/api/v1"
    # 对外访问地址，用于拼接静态图片等资源 URL
    public_base_url: str = "http://127.0.0.1:8000"
    debug: bool = True
    log_level: str = "INFO"

    # SQLAlchemy 异步 URL。默认 SQLite，换库只需改这一项。
    database_url: str = f"sqlite+aiosqlite:///{(BASE_DIR / 'data' / 'liankong.db').as_posix()}"
    db_echo: bool = False
    auto_create_tables: bool = True
    seed_on_startup: bool = True

    # 连接池（SQLite 使用 NullPool，以下参数仅对 PostgreSQL / MySQL 等生效）
    db_pool_size: int = Field(default=10, ge=1, le=200)
    db_max_overflow: int = Field(default=20, ge=0, le=500)
    db_pool_timeout: float = Field(default=30.0, gt=0, le=300)
    db_pool_recycle: int = Field(default=1800, ge=-1, le=86400)
    db_pool_use_lifo: bool = True
    # 建立 TCP 连接的超时（秒），按驱动转换为 timeout / connect_timeout
    db_connect_timeout: float = Field(default=10.0, gt=0, le=60)

    # 启动自检：首次连接数据库失败时按间隔重试，全部失败则终止启动
    db_startup_check: bool = True
    db_startup_check_retries: int = Field(default=3, ge=1, le=10)
    db_startup_check_interval: float = Field(default=2.0, ge=0, le=30)

    cors_origins: str = (
        "http://localhost:5173,http://127.0.0.1:5173,"
        "http://localhost:5174,http://127.0.0.1:5174"
    )
    timezone: str = "Asia/Shanghai"

    @property
    def cors_origin_list(self) -> list[str]:
        return [item.strip() for item in self.cors_origins.split(",") if item.strip()]

    def normalized_database_url(self) -> str:
        """把常见的短 URL 自动补全为异步驱动，降低换库成本。"""
        url = self.database_url.strip()
        if url.startswith("postgres://"):
            return "postgresql+asyncpg://" + url[len("postgres://") :]
        if url.startswith("postgresql://"):
            return "postgresql+asyncpg://" + url[len("postgresql://") :]
        if url.startswith("mysql://"):
            return "mysql+aiomysql://" + url[len("mysql://") :]
        return url


@lru_cache
def get_settings() -> Settings:
    return Settings()
