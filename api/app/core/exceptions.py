from typing import Any


class AppError(Exception):
    """业务异常：由全局异常处理器转换为统一响应结构。"""

    def __init__(
        self,
        message: str,
        *,
        code: int = 40000,
        status_code: int = 400,
        data: Any = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.code = code
        self.status_code = status_code
        self.data = data


class NotFoundError(AppError):
    def __init__(self, message: str, *, code: int = 40400) -> None:
        super().__init__(message, code=code, status_code=404)


class ConflictError(AppError):
    def __init__(self, message: str, *, code: int = 40900) -> None:
        super().__init__(message, code=code, status_code=409)


class ValidationError(AppError):
    def __init__(self, message: str, *, code: int = 42200) -> None:
        super().__init__(message, code=code, status_code=422)
