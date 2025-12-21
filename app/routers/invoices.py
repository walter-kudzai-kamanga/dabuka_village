from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from uuid import uuid4
from datetime import datetime
from app.schemas import InvoiceResponse
from app.core.database import SessionLocal
from app.core.tenant import current_tenant
from app.core.subscription import enforce_invoice_limit
from app.models.invoice import Invoice
from app.models.property import Property
from app.models.subscription import Subscription
from app.core.security import get_current_user 
from app.models.user import User
router = APIRouter(
    prefix="/invoices",
    tags=["Invoices"]
)

@router.get("/", response_model=List[InvoiceResponse])
async def list_invoices(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),ing
    db: Session = Depends(get_db)
):
    
    invoices = db.query(Invoice)\
        .filter(Invoice.tenant_id == current_user.community_id)\
        .offset(skip)\
        .limit(limit)\
        .all()
    return invoices
# -------------------------
# Database Dependency
# -------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# -------------------------
# List Invoices
# -------------------------
@router.get(
    "/",
    status_code=status.HTTP_200_OK,
    response_model=List[InvoiceResponse] 
)
def list_invoices(
    db: Session = Depends(get_db)
):
    tenant_id = current_tenant.get()
    
    if not tenant_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="X-Tenant-ID header is required"
        )
    
    # Query invoices for the current tenant, ordered by date (newest first)
    db_invoices = db.query(Invoice).filter(
        Invoice.tenant_id == tenant_id
    ).order_by(Invoice.date.desc()).all()
    
    # Format the response to match InvoiceResponse schema
    invoices = []
    for db_invoice in db_invoices:
        invoice_data = {
            "id": db_invoice.id,
            "date": db_invoice.date.isoformat(),
            "dueDate": db_invoice.due_date.isoformat(),
            "amount": float(db_invoice.amount) if db_invoice.amount is not None else 0.0,
            "status": db_invoice.status,
            "description": db_invoice.description,
            "items": db_invoice.items or [],
            "paidDate": db_invoice.paid_date.isoformat() if db_invoice.paid_date else None
        }
        invoices.append(invoice_data)
    
    return invoices
# -------------------------
# Get Single Invoice
# -------------------------
@router.get(
    "/{invoice_id}",
    status_code=status.HTTP_200_OK
)
def get_invoice(
    invoice_id: str,
    db: Session = Depends(get_db)
):
    tenant_id = current_tenant.get()

    invoice = (
        db.query(Invoice)
        .filter(
            Invoice.id == invoice_id,
            Invoice.tenant_id == tenant_id
        )
        .first()
    )

    if not invoice:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found"
        )

    return {
        "invoice_id": invoice.id,
        "property_id": invoice.property_id,
        "amount": invoice.amount,
        "status": invoice.status,
        "created_at": invoice.created_at
    }


# -------------------------
# Create Invoice
# -------------------------
@router.post(
    "/",
    status_code=status.HTTP_201_CREATED
)
def create_invoice(
    property_id: str,
    amount: float,
    db: Session = Depends(get_db)
):
    tenant_id = current_tenant.get()

    # 1️⃣ Validate property ownership
    property_obj = (
        db.query(Property)
        .filter(
            Property.id == property_id,
            Property.community_id == tenant_id
        )
        .first()
    )

    if not property_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Property not found in this community"
        )

    # 2️⃣ Subscription enforcement (community-level)
    subscription = (
        db.query(Subscription)
        .filter(Subscription.tenant_id == tenant_id)
        .first()
    )

    if not subscription:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No active subscription for this community"
        )

    enforce_invoice_limit(subscription)

    # 3️⃣ Create invoice
    invoice = Invoice(
        id=str(uuid4()),
        tenant_id=tenant_id,
        property_id=property_id,
        amount=amount,
        status="unpaid",
        created_at=datetime.utcnow()
    )

    db.add(invoice)

    # 4️⃣ Update subscription usage
    subscription.invoices_used += 1

    db.commit()
    db.refresh(invoice)

    return {
        "message": "Invoice created successfully",
        "invoice": {
            "invoice_id": invoice.id,
            "property_id": invoice.property_id,
            "amount": invoice.amount,
            "status": invoice.status,
            "created_at": invoice.created_at
        },
        "subscription": {
            "plan": subscription.plan,
            "invoices_used": subscription.invoices_used,
            "invoice_limit": subscription.invoice_limit
        }
    }


# -------------------------
# Mark Invoice as Paid
# -------------------------
@router.post(
    "/{invoice_id}/pay",
    status_code=status.HTTP_200_OK
)
def mark_invoice_paid(
    invoice_id: str,
    db: Session = Depends(get_db)
):
    tenant_id = current_tenant.get()

    invoice = (
        db.query(Invoice)
        .filter(
            Invoice.id == invoice_id,
            Invoice.tenant_id == tenant_id
        )
        .first()
    )

    if not invoice:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found"
        )

    if invoice.status == "paid":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invoice already paid"
        )

    invoice.status = "paid"
    invoice.paid_at = datetime.utcnow()

    db.commit()

    return {
        "message": "Invoice marked as paid",
        "invoice_id": invoice.id,
        "status": invoice.status
    }
