from datetime import datetime
from typing import Annotated, Generic, TypeVar

from pydantic import BaseModel, ConfigDict, PlainSerializer
from pydantic.alias_generators import to_camel


class APIModel(BaseModel):
    """统一模型基类：对外 camelCase，对内 snake_case。"""

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
    )


def _minute(value: datetime | None) -> str:
    return value.strftime("%Y-%m-%d %H:%M") if value else ""


def _second(value: datetime | None) -> str:
    return value.strftime("%Y-%m-%d %H:%M:%S") if value else ""


MinuteTime = Annotated[datetime, PlainSerializer(_minute, return_type=str)]
SecondTime = Annotated[datetime, PlainSerializer(_second, return_type=str)]

DataT = TypeVar("DataT")


class ApiResponse(APIModel, Generic[DataT]):
    code: int = 0
    message: str = "ok"
    data: DataT | None = None


class Page(APIModel, Generic[DataT]):
    items: list[DataT]
    total: int
    page: int
    page_size: int
