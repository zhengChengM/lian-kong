from typing import Any

from fastapi.responses import JSONResponse


def success(data: Any = None, message: str = "ok") -> dict[str, Any]:
    """统一成功响应结构，与前端请求层约定一致。"""
    return {"code": 0, "message": message, "data": data}


def error_response(
    *,
    status_code: int,
    code: int,
    message: str,
    data: Any = None,
) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={"code": code, "message": message, "data": data},
    )
