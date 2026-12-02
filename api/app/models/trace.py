from datetime import date, datetime
from typing import Any

from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Table,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.core.ids import new_id
from app.models.base import TimestampMixin

# 产品与主体的多对多关联：同一主体可服务多个产品
product_entities = Table(
    "product_entities",
    Base.metadata,
    Column("product_id", String(64), ForeignKey("trace_products.id", ondelete="CASCADE"), primary_key=True),
    Column("entity_id", String(64), ForeignKey("entities.id", ondelete="CASCADE"), primary_key=True),
)


class TraceProduct(Base, TimestampMixin):
    """溯源商品：一个溯源码对应一件商品的完整链路。"""

    __tablename__ = "trace_products"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: new_id("p"))
    trace_code: Mapped[str] = mapped_column(String(32), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    brand: Mapped[str] = mapped_column(String(64), default="", nullable=False)
    spec: Mapped[str] = mapped_column(String(64), default="", nullable=False)
    category: Mapped[str] = mapped_column(String(32), index=True, default="", nullable=False)
    thumb: Mapped[str] = mapped_column(Text, default="", nullable=False)
    batch_no: Mapped[str] = mapped_column(String(64), index=True, default="", nullable=False)
    production_date: Mapped[date] = mapped_column(Date, nullable=False)
    expiry_date: Mapped[date] = mapped_column(Date, nullable=False)
    shelf_life: Mapped[str] = mapped_column(String(32), default="", nullable=False)
    origin: Mapped[str] = mapped_column(String(128), default="", nullable=False)
    price: Mapped[str] = mapped_column(String(32), default="", nullable=False)
    summary: Mapped[list[dict[str, Any]]] = mapped_column(default=list, nullable=False)

    # 存证信息（真实项目中可由区块链服务回写）
    block_chain: Mapped[str] = mapped_column(String(64), default="", nullable=False)
    block_tx_hash: Mapped[str] = mapped_column(String(128), default="", nullable=False)
    block_height: Mapped[str] = mapped_column(String(32), default="", nullable=False)
    block_time: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    duration_days: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    distance_km: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    nodes: Mapped[list["TraceNode"]] = relationship(
        back_populates="product",
        cascade="all, delete-orphan",
        order_by="TraceNode.time",
        lazy="selectin",
    )
    certificates: Mapped[list["TraceCertificate"]] = relationship(
        back_populates="product",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
    entities: Mapped[list["Entity"]] = relationship(
        secondary=product_entities,
        back_populates="products",
        lazy="selectin",
    )


class TraceNode(Base):
    """链路节点：六个环节之一，记录时间、地点、操作人与关键指标。"""

    __tablename__ = "trace_nodes"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: new_id("n"))
    product_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("trace_products.id", ondelete="CASCADE"), index=True, nullable=False
    )
    stage: Mapped[str] = mapped_column(String(32), index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(128), nullable=False)
    org: Mapped[str] = mapped_column(String(128), default="", nullable=False)
    time: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    location: Mapped[str] = mapped_column(String(128), default="", nullable=False)
    address: Mapped[str] = mapped_column(String(255), default="", nullable=False)
    operator: Mapped[str | None] = mapped_column(String(64), nullable=True)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    metrics: Mapped[list[dict[str, Any]]] = mapped_column(default=list, nullable=False)
    images: Mapped[list[str]] = mapped_column(default=list, nullable=False)
    batch_no: Mapped[str | None] = mapped_column(String(64), nullable=True)
    cert_ids: Mapped[list[str]] = mapped_column(default=list, nullable=False)
    status: Mapped[str] = mapped_column(String(16), default="done", nullable=False)

    product: Mapped[TraceProduct] = relationship(back_populates="nodes")


class Entity(Base, TimestampMixin):
    """接入主体：原料、供应、生产、经销、零售五类角色。"""

    __tablename__ = "entities"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: new_id("e"))
    name: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    role: Mapped[str] = mapped_column(String(32), index=True, nullable=False)
    stage: Mapped[str] = mapped_column(String(32), index=True, nullable=False)
    credit_code: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
    address: Mapped[str] = mapped_column(String(255), default="", nullable=False)
    contact: Mapped[str] = mapped_column(String(32), default="", nullable=False)
    phone: Mapped[str] = mapped_column(String(32), default="", nullable=False)
    tags: Mapped[list[str]] = mapped_column(default=list, nullable=False)
    verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    product_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    joined_at: Mapped[date] = mapped_column(Date, nullable=False)

    products: Mapped[list[TraceProduct]] = relationship(
        secondary=product_entities,
        back_populates="entities",
    )


class TraceCertificate(Base, TimestampMixin):
    """凭证：既服务于商品链路，也服务于管理端凭证管理。"""

    __tablename__ = "certificates"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: new_id("cert"))
    product_id: Mapped[str | None] = mapped_column(
        String(64), ForeignKey("trace_products.id", ondelete="CASCADE"), index=True, nullable=True
    )
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    issuer: Mapped[str] = mapped_column(String(128), default="", nullable=False)
    no: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    issued_at: Mapped[date] = mapped_column(Date, nullable=False)
    expires_at: Mapped[date] = mapped_column(Date, index=True, nullable=False)
    summary: Mapped[str] = mapped_column(Text, default="", nullable=False)
    image: Mapped[str | None] = mapped_column(Text, nullable=True)
    entity: Mapped[str] = mapped_column(String(128), default="", nullable=False)
    product_name: Mapped[str] = mapped_column(String(128), default="", nullable=False)
    stage: Mapped[str] = mapped_column(String(32), default="manufacture", nullable=False)

    product: Mapped[TraceProduct | None] = relationship(back_populates="certificates")
