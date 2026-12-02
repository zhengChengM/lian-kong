from datetime import date, datetime

from sqlalchemy import Date, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.core.ids import new_id
from app.models.base import TimestampMixin
from app.models.trace import TraceProduct


class Batch(Base, TimestampMixin):
    """生产/流通批次，与商品通过 product_code（溯源码）弱关联。"""

    __tablename__ = "batches"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: new_id("b"))
    batch_no: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    product_id: Mapped[str | None] = mapped_column(
        String(64), ForeignKey("trace_products.id", ondelete="SET NULL"), index=True, nullable=True
    )
    product_name: Mapped[str] = mapped_column(String(128), default="", nullable=False)
    product_code: Mapped[str] = mapped_column(String(32), index=True, default="", nullable=False)
    brand: Mapped[str] = mapped_column(String(64), default="", nullable=False)
    category: Mapped[str] = mapped_column(String(32), index=True, default="", nullable=False)
    specification: Mapped[str] = mapped_column(String(64), default="", nullable=False)
    thumb: Mapped[str] = mapped_column(Text, default="", nullable=False)
    production_date: Mapped[date] = mapped_column(Date, nullable=False)
    expiry_date: Mapped[date] = mapped_column(Date, nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    unit: Mapped[str] = mapped_column(String(16), default="件", nullable=False)
    progress: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    current_node: Mapped[str] = mapped_column(String(32), default="origin", nullable=False)
    status: Mapped[str] = mapped_column(String(16), index=True, default="pending", nullable=False)

    product: Mapped[TraceProduct | None] = relationship()
