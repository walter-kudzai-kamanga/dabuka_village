from sqlalchemy import (
    Column,
    String,
    DateTime,
    Numeric,
    ForeignKey,
    Enum,
    Boolean,
    Index
)
from sqlalchemy.sql import func
from app.core.database import Base
import enum

from sqlalchemy import Column, String, Float, DateTime
from sqlalchemy.sql import func
from app.core.database import Base

# -------------------------
# ENUMS
# -------------------------
class PaymentMethod(str, enum.Enum):
    CASH = "cash"
    BANK = "bank"
    MOBILE_MONEY = "mobile_money"
    CARD = "card"


class PaymentStatus(str, enum.Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    REVERSED = "reversed"


# -------------------------
# PAYMENT MODEL
# -------------------------
class Payment(Base):
    __tablename__ = "payments"

    id = Column(String, primary_key=True)

    # Multi-tenancy
    community_id = Column(String, index=True, nullable=False)

    # Relationships
    invoice_id = Column(
        String,
        ForeignKey("invoices.id", ondelete="SET NULL"),
        nullable=True
    )

    property_id = Column(
        String,
        ForeignKey("properties.id", ondelete="CASCADE"),
        nullable=False
    )

    # Payment details
    amount = Column(Numeric(12, 2), nullable=False)

    payment_method = Column(
        Enum(PaymentMethod, name="payment_method_enum"),
        nullable=False
    )

    status = Column(
        Enum(PaymentStatus, name="payment_status_enum"),
        default=PaymentStatus.PENDING,
        nullable=False
    )

    transaction_ref = Column(String, unique=True, nullable=False)

    paid_by = Column(String, nullable=False)  # resident / owner name
    received_by = Column(String, nullable=True)  # staff username (if manual)

    # Flags
    is_manual = Column(Boolean, default=False)
    is_reconciled = Column(Boolean, default=False)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)
    reversed_at = Column(DateTime(timezone=True), nullable=True)

    # -------------------------
    # Indexes
    # -------------------------
    __table_args__ = (
        Index("idx_payment_invoice", "invoice_id"),
        Index("idx_payment_property", "property_id"),
        Index("idx_payment_method", "payment_method"),
    )

    # -------------------------
    # Helpers
    # -------------------------
    def mark_completed(self):
        self.status = PaymentStatus.COMPLETED
        self.completed_at = func.now()

    def mark_failed(self):
        self.status = PaymentStatus.FAILED

    def mark_reversed(self):
        self.status = PaymentStatus.REVERSED
        self.reversed_at = func.now()

#
# class Payment(Base):
#     __tablename__ = "payments"
#
#     id = Column(String, primary_key=True)
#     community_id = Column(String, nullable=False, index=True)
#     invoice_id = Column(String, nullable=False)
#     amount = Column(Float, nullable=False)
#     method = Column(String, nullable=False)  # e.g., "cash", "mobile_money"
#     status = Column(String, default="pending")
#     created_at = Column(DateTime(timezone=True), server_default=func.now())
#     updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
