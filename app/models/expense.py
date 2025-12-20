from sqlalchemy import (
    Column,
    String,
    DateTime,
    Numeric,
    ForeignKey,
    Enum,
    Boolean,
    Index,
    Text
)
from sqlalchemy.sql import func
from app.core.database import Base
import enum


# -------------------------
# ENUMS
# -------------------------
class ExpenseCategory(str, enum.Enum):
    MAINTENANCE = "maintenance"
    SECURITY = "security"
    UTILITIES = "utilities"
    SALARIES = "salaries"
    CLEANING = "cleaning"
    ADMIN = "admin"
    OTHER = "other"


class ExpenseStatus(str, enum.Enum):
    DRAFT = "draft"
    SUBMITTED = "submitted"
    APPROVED = "approved"
    PAID = "paid"
    REJECTED = "rejected"


class ExpensePaymentMethod(str, enum.Enum):
    CASH = "cash"
    BANK = "bank"
    MOBILE_MONEY = "mobile_money"
    CARD = "card"


# -------------------------
# EXPENSE MODEL
# -------------------------
class Expense(Base):
    __tablename__ = "expenses"

    id = Column(String, primary_key=True)

    # Multi-tenancy
    community_id = Column(String, index=True, nullable=False)

    # Classification
    category = Column(
        Enum(ExpenseCategory, name="expense_category_enum"),
        nullable=False
    )

    status = Column(
        Enum(ExpenseStatus, name="expense_status_enum"),
        default=ExpenseStatus.DRAFT,
        nullable=False
    )

    # Expense details
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)

    amount = Column(Numeric(12, 2), nullable=False)

    vendor_name = Column(String, nullable=True)
    reference_number = Column(String, unique=True, nullable=True)

    # Payment
    payment_method = Column(
        Enum(ExpensePaymentMethod, name="expense_payment_method_enum"),
        nullable=True
    )

    paid = Column(Boolean, default=False)

    # Relations
    property_id = Column(
        String,
        ForeignKey("properties.id", ondelete="SET NULL"),
        nullable=True
    )

    payment_id = Column(
        String,
        ForeignKey("payments.id", ondelete="SET NULL"),
        nullable=True
    )

    # Approval workflow
    submitted_by = Column(String, nullable=False)
    approved_by = Column(String, nullable=True)
    rejected_reason = Column(Text, nullable=True)

    # Dates
    expense_date = Column(DateTime(timezone=True), nullable=False)
    paid_at = Column(DateTime(timezone=True), nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )

    # -------------------------
    # Indexes
    # -------------------------
    __table_args__ = (
        Index("idx_expense_category", "category"),
        Index("idx_expense_status", "status"),
        Index("idx_expense_community", "community_id"),
    )

    # -------------------------
    # Helpers
    # -------------------------
    def submit(self):
        self.status = ExpenseStatus.SUBMITTED

    def approve(self, approver: str):
        self.status = ExpenseStatus.APPROVED
        self.approved_by = approver

    def reject(self, reason: str):
        self.status = ExpenseStatus.REJECTED
        self.rejected_reason = reason

    def mark_paid(self, payment_id: str):
        self.status = ExpenseStatus.PAID
        self.payment_id = payment_id
        self.paid = True
        self.paid_at = func.now()
