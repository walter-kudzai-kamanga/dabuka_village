from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from uuid import uuid4
from datetime import datetime
import hmac
import hashlib

from app.core.database import SessionLocal
from app.core.tenant import current_tenant
from app.models.payment import Payment
from app.models.invoice import Invoice
from app.models.webhook_event import WebhookEvent

router = APIRouter(
    prefix="/webhooks",
    tags=["Webhooks"]
)

WEBHOOK_SECRET = "super-secret-key"  # move to env in production


# -------------------------
# Database Dependency
# -------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ======================================================
# 🔐 SIGNATURE VERIFICATION
# ======================================================
def verify_signature(payload: bytes, signature: str):
    computed = hmac.new(
        WEBHOOK_SECRET.encode(),
        payload,
        hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(computed, signature):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid webhook signature"
        )


# ======================================================
# 💳 PAYMENT WEBHOOK
# ======================================================
@router.post(
    "/payments",
    status_code=status.HTTP_200_OK
)
async def payment_webhook(
    request: Request,
    db: Session = Depends(get_db)
):
    raw_body = await request.body()
    signature = request.headers.get("X-Signature")

    if not signature:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing signature header"
        )

    # 🔐 Verify webhook authenticity
    verify_signature(raw_body, signature)

    payload = await request.json()

    # -------------------------
    # Required Fields Validation
    # -------------------------
    required_fields = [
        "event_id",
        "community_id",
        "invoice_id",
        "amount",
        "payment_method",
        "transaction_ref"
    ]

    for field in required_fields:
        if field not in payload:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Missing field: {field}"
            )

    # -------------------------
    # Idempotency Check
    # -------------------------
    existing_event = (
        db.query(WebhookEvent)
        .filter(WebhookEvent.external_event_id == payload["event_id"])
        .first()
    )

    if existing_event:
        return {
            "status": "ignored",
            "reason": "Duplicate webhook event"
        }

    # -------------------------
    # Validate Invoice
    # -------------------------
    invoice = (
        db.query(Invoice)
        .filter(
            Invoice.id == payload["invoice_id"],
            Invoice.community_id == payload["community_id"]
        )
        .first()
    )

    if not invoice:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found"
        )

    if invoice.status == "paid":
        return {
            "status": "ignored",
            "reason": "Invoice already settled"
        }

    # -------------------------
    # Record Payment
    # -------------------------
    payment = Payment(
        id=str(uuid4()),
        community_id=payload["community_id"],
        property_id=invoice.property_id,
        invoice_id=invoice.id,
        amount=payload["amount"],
        payment_method=payload["payment_method"],
        transaction_ref=payload["transaction_ref"],
        created_at=datetime.utcnow()
    )

    db.add(payment)

    # -------------------------
    # Mark Invoice Paid
    # -------------------------
    invoice.status = "paid"
    invoice.paid_at = datetime.utcnow()

    # -------------------------
    # Save Webhook Event
    # -------------------------
    webhook_event = WebhookEvent(
        id=str(uuid4()),
        external_event_id=payload["event_id"],
        payload=payload,
        received_at=datetime.utcnow()
    )

    db.add(webhook_event)

    db.commit()

    return {
        "status": "success",
        "message": "Payment processed successfully",
        "invoice_id": invoice.id,
        "payment_id": payment.id
    }
