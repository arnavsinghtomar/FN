import uuid
from datetime import datetime, timezone

from sqlalchemy import String, Boolean, Integer, Float, DateTime, Text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB, ARRAY
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Service(Base):
    __tablename__ = "services"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    seller_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    category: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    subcategory: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)

    base_price: Mapped[float] = mapped_column(Float, nullable=False)
    pricing_model: Mapped[str] = mapped_column(String(20), nullable=False)  # fixed, hourly, monthly
    estimated_cost: Mapped[float | None] = mapped_column(Float, nullable=True)

    timeline_min_days: Mapped[int] = mapped_column(Integer, nullable=False)
    timeline_max_days: Mapped[int] = mapped_column(Integer, nullable=False)

    regions: Mapped[list[str] | None] = mapped_column(ARRAY(String), nullable=True)
    certifications: Mapped[list[str] | None] = mapped_column(ARRAY(String), nullable=True)

    default_liability: Mapped[str | None] = mapped_column(Text, nullable=True)
    default_termination: Mapped[str | None] = mapped_column(Text, nullable=True)

    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    vector_db_id: Mapped[str | None] = mapped_column(String(255), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    # Relationships
    seller = relationship("User", back_populates="services")
    tiers = relationship("ServiceTier", back_populates="service", cascade="all, delete-orphan", lazy="selectin")


class ServiceTier(Base):
    __tablename__ = "service_tiers"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    service_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("services.id", ondelete="CASCADE"), nullable=False)

    name: Mapped[str] = mapped_column(String(50), nullable=False)  # basic, standard, premium
    price: Mapped[float] = mapped_column(Float, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)

    service = relationship("Service", back_populates="tiers")
