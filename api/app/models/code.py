from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.core.time import now_local
from app.models.trace import TraceProduct


class TraceCode(Base):
    """溯源码：一枚码对应一个商品，记录激活与扫码情况。"""

    __tablename__ = "trace_codes"

    code: Mapped[str] = mapped_column(String(32), primary_key=True)
    product_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("trace_products.id", ondelete="CASCADE"), index=True, nullable=False
    )
    product_code: Mapped[str] = mapped_column(String(32), index=True, default="", nullable=False)
    product_name: Mapped[str] = mapped_column(String(128), default="", nullable=False)
    batch_no: Mapped[str] = mapped_column(String(64), index=True, default="", nullable=False)
    status: Mapped[str] = mapped_column(String(16), index=True, default="idle", nullable=False)
    scans: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    first_scan_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    activated_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now_local, nullable=False)

    product: Mapped[TraceProduct] = relationship()
