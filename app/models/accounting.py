from sqlalchemy import Column, String, DateTime, Float, Enum
from sqlalchemy.sql import func
from app.core.database import Base
import enum

class AccountType(str, enum.Enum):
    ASSET = "asset"
    LIABILITY = "liability"
    EXPENSE = "expense"
    REVENUE = "revenue"

class AccountingEntry(Base):
    __tablename__ = "accounting_entries"

    id = Column(String, primary_key=True)
    community_id = Column(String, nullable=False)
    description = Column(String, nullable=False)
    debit_account = Column(String, nullable=False)
    credit_account = Column(String, nullable=False)
    amount = Column(Float, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
