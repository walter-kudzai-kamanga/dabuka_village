import uuid
from sqlalchemy import (
    Column,
    String,
    Boolean,
    DateTime,
    Integer,
    JSON,
    Enum,
    Text
)
from sqlalchemy.sql import func
from app.core.database import Base
import enum
from sqlalchemy.orm import relationship

# -----------------------------
# Subscription Status Enum
# -----------------------------
class SubscriptionStatus(str, enum.Enum):
    TRIAL = "trial"
    ACTIVE = "active"
    SUSPENDED = "suspended"
    CANCELLED = "cancelled"
    EXPIRED = "expired"


# -----------------------------
# Tenant / Community Model
# -----------------------------
class Tenant(Base):
    """
    Represents a gated community (e.g. Dabuka Village)
    Each tenant is fully isolated logically.
    """
    __tablename__ = "tenants"

    # -------------------------
    # Core Identity
    # -------------------------
    id = Column(
        String,
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    name = Column(String(255), nullable=False, unique=True)
    slug = Column(String(100), nullable=False, unique=True, index=True)

    description = Column(Text, nullable=True)

    # -------------------------
    # Contact & Address
    # -------------------------
    email = Column(String(255), nullable=True)
    phone = Column(String(50), nullable=True)
    address = Column(Text, nullable=True)
    # Relationships
    residents = relationship("Resident", back_populates="tenant", cascade="all, delete-orphan")
    invoices = relationship("Invoice", back_populates="tenant", cascade="all, delete-orphan")
    # -------------------------
    # Branding (PDFs, Emails)
    # -------------------------
    logo_url = Column(String(500), nullable=True)
    primary_color = Column(String(20), default="#0F172A")
    secondary_color = Column(String(20), default="#38BDF8")
    footer_text = Column(String(255), nullable=True)

    # -------------------------
    # Subscription & Billing
    # -------------------------
    subscription_status = Column(
        Enum(SubscriptionStatus),
        default=SubscriptionStatus.TRIAL,
        nullable=False
    )

    subscription_plan = Column(String(100), default="basic")
    subscription_start = Column(DateTime(timezone=True), nullable=True)
    subscription_end = Column(DateTime(timezone=True), nullable=True)

    # Usage limits (enforced in services)
    max_users = Column(Integer, default=50)
    max_properties = Column(Integer, default=500)
    max_invoices_per_month = Column(Integer, default=1000)

    # Tracks usage per billing cycle
    usage_counters = Column(
        JSON,
        default=dict  # { "invoices_this_month": 0, "payments_this_month": 0 }
    )

    # -------------------------
    # Feature Flags
    # -------------------------
    features = Column(
        JSON,
        default=lambda: {
            "payments": True,
            "expenses": True,
            "reports": True,
            "pdf_invoices": True,
            "sms_notifications": False,
            "email_notifications": True,
            "webhooks": False
        }
    )

    # -------------------------
    # Security & Status
    # -------------------------
    is_active = Column(Boolean, default=True)
    is_deleted = Column(Boolean, default=False)

    # -------------------------
    # Audit Fields
    # -------------------------
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )

    created_by = Column(String, nullable=True)
    updated_by = Column(String, nullable=True)

    # -------------------------
    # Helper Methods
    # -------------------------
    def is_subscription_valid(self) -> bool:
        return (
            self.subscription_status == SubscriptionStatus.ACTIVE
            and self.is_active
            and not self.is_deleted
        )

    def can_create_invoice(self) -> bool:
        usage = self.usage_counters or {}
        return usage.get("invoices_this_month", 0) < self.max_invoices_per_month
