from pydantic import BaseModel
from typing import List, Optional
from datetime import date

class InvoiceItemBase(BaseModel):
    name: str
    amount: float
    quantity: int

class InvoiceItem(InvoiceItemBase):
    class Config:
        from_attributes = True  # Updated from orm_mode

class InvoiceResponse(BaseModel):
    id: str
    date: str  # Using string to match your mock data format
    dueDate: str
    amount: float
    status: str
    description: str
    items: List[InvoiceItem]
    paidDate: Optional[str] = None

    class Config:
        from_attributes = True  # Updated from orm_mode