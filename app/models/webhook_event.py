from sqlalchemy import (
    Column,
    String,
    DateTime,
    Text,
    Enum,
    Boolean,
    JSON,
    Index
)
from sqlalchemy.sql import func
from app.core.database import Base
import enum


# -------------------------
# ENUMS
# -------------------------
class WebhookEventStatus(str, enum.Enum):
    PENDING = "pending"
    PROCESSED = "processed"
    FAILED = "failed"
    RETRY = "retry"


class WebhookEventType(str, enum.Enum):
    PAYMENT = "payment"
    INVOICE = "invoice"
    EXPENSE = "expense"
    OTHER = "other"


# -------------------------
# WEBHOOK EVENT MODEL
# -------------------------
class WebhookEvent(Base):
    __tablename__ = "webhook_events"

    id = Column(String, primary_key=True)

    # Multi-tenant
    community_id = Column(String, nullable=False, index=True)

    # Event classification
    event_type = Column(Enum(WebhookEventType, name="webhook_event_type_enum"), nullable=False)
    status = Column(Enum(WebhookEventStatus, name="webhook_event_status_enum"), default=WebhookEventStatus.PENDING)

    # Source & payload
    source = Column(String, nullable=False)  # e.g., "ecocash", "stripe", "bank_api"
    payload = Column(JSON, nullable=False)  # raw JSON from external service

    # Tracking
    retries = Column(String, default="0")  # number of retry attempts
    processed_at = Column(DateTime(timezone=True), nullable=True)
    failed_at = Column(DateTime(timezone=True), nullable=True)
    next_retry_at = Column(DateTime(timezone=True), nullable=True)

    # Audit
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    __table_args__ = (
        Index("idx_webhook_community", "community_id"),
        Index("idx_webhook_status", "status"),
        Index("idx_webhook_event_type", "event_type"),
    )

    # -------------------------
    # Helper Methods
    # -------------------------
    def mark_processed(self):
        self.status = WebhookEventStatus.PROCESSED
        self.processed_at = func.now()

    def mark_failed(self):
        self.status = WebhookEventStatus.FAILED
        self.failed_at = func.now()

    def schedule_retry(self, next_time):
        self.status = WebhookEventStatus.RETRY
        self.next_retry_at = next_time
