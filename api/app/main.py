import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from app import models  # noqa: F401  确保模型注册到 Base.metadata
from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.database import Base, SessionLocal, check_database_connection, engine
from app.core.exceptions import AppError
from app.core.response import error_response, success
from app.db.seed import seed_if_empty

logger = logging.getLogger("liankong")
settings = get_settings()

logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)


@asynccontextmanager
async def lifespan(_: FastAPI):
    # 启动自检：数据库不可用时直接终止启动，避免带病提供服务
    await check_database_connection()
    if settings.auto_create_tables:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
    if settings.seed_on_startup:
        async with SessionLocal() as session:
            await seed_if_empty(session)
    yield
    await engine.dispose()


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description="链控全链路溯源平台后端 API（PC 管理端 + 移动端）",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

app.mount(
    "/static",
    StaticFiles(directory=str(Path(__file__).resolve().parents[1] / "static")),
    name="static",
)

allow_all = "*" in settings.cors_origin_list
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if allow_all else settings.cors_origin_list,
    allow_credentials=not allow_all,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(AppError)
async def handle_app_error(_: Request, exc: AppError):
    return error_response(
        status_code=exc.status_code,
        code=exc.code,
        message=exc.message,
        data=exc.data,
    )


@app.exception_handler(RequestValidationError)
async def handle_validation_error(_: Request, exc: RequestValidationError):
    errors = exc.errors()
    message = "请求参数校验失败"
    if errors:
        first = errors[0]
        location = ".".join(str(item) for item in first.get("loc", []) if item != "body")
        message = f"{location}: {first.get('msg', message)}" if location else first.get("msg", message)
    return error_response(status_code=422, code=42200, message=message, data=errors)


@app.exception_handler(StarletteHTTPException)
async def handle_http_error(_: Request, exc: StarletteHTTPException):
    message = exc.detail if isinstance(exc.detail, str) else "请求处理失败"
    return error_response(
        status_code=exc.status_code,
        code=exc.status_code * 100,
        message=message,
    )


@app.exception_handler(Exception)
async def handle_unexpected_error(_: Request, exc: Exception):
    logger.exception("Unhandled error", exc_info=exc)
    return error_response(status_code=500, code=50000, message="服务异常，请稍后重试")


@app.get("/health", tags=["系统"], summary="健康检查")
async def health():
    return success(
        {
            "status": "ok",
            "env": settings.app_env,
            "autoCreateTables": settings.auto_create_tables,
            "database": {
                "dialect": engine.dialect.name,
                "driver": engine.dialect.driver,
                "pool": type(engine.pool).__name__,
            },
        }
    )


@app.get("/", tags=["系统"], summary="服务入口")
async def index():
    return success(
        {
            "name": settings.app_name,
            "docs": "/docs",
            "apiPrefix": settings.api_prefix,
        }
    )


app.include_router(api_router, prefix=settings.api_prefix)
