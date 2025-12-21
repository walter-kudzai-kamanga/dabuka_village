# app/schemas/invoice.py
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field
from enum import Enum

class InvoiceStatus(str, Enum):
    DRAFT = "draft"
    SENT = "sent"
    PAID = "paid"
    OVERDUE = "overdue"
    CANCELLED = "cancelled"

class InvoiceItemCreate(BaseModel):
    description: str
    quantity: float
    unit_price: float
    tax_rate: float = 0.0

class InvoiceItemResponse(InvoiceItemCreate):
    id: str
    total: float
    tax_amount: float
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class InvoiceBase(BaseModel):
    invoice_number: str
    due_date: datetime
    status: InvoiceStatus = InvoiceStatus.DRAFT
    notes: Optional[str] = None
    terms: Optional[str] = None

class InvoiceCreate(InvoiceBase):
    items: List[InvoiceItemCreate]
    customer_id: str

class InvoiceUpdate(BaseModel):
    due_date: Optional[datetime] = None
    status: Optional[InvoiceStatus] = None
    notes: Optional[str] = None
    terms: Optional[str] = None

class InvoiceResponse(InvoiceBase):
    id: str
    subtotal: float
    tax_amount: float
    total: float
    balance_due: float
    created_at: datetime
    updated_at: datetime
    items: List[InvoiceItemResponse]
    customer_id: str
    issued_by: str

    class Config:
        from_attributes = True