# app/models/tenant.py
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy import Text, Boolean, TIMESTAMP, func
from datetime import datetime
import uuid
from app.core.db import Base

class Tenant(Base):
    __tablename__ = "tenants"

    domain: Mapped[str] = mapped_column(Text, primary_key=True)
    client_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    theme_config: Mapped[dict] = mapped_column(JSONB, nullable=False)

    brand_name: Mapped[str | None] = mapped_column(Text, nullable=True)
    active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default="true")

    script_in_head: Mapped[str | None] = mapped_column(Text, nullable=True)
    script_in_body: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
