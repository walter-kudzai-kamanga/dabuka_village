from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.core.auth import get_current_user
from app.models.invoice import Invoice
from app.services.payment_services import process_payment

router = APIRouter(prefix="/payments", tags=["Payments"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/")
def make_payment(
    payload: dict,
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):
    required = [
        "invoice_id",
        "amount",
        "payment_method",
        "transaction_ref"
    ]

    for field in required:
        if field not in payload:
            raise HTTPException(
                status_code=400,
                detail=f"Missing field: {field}"
            )

    invoice = (
        db.query(Invoice)
        .filter(
            Invoice.id == payload["invoice_id"],
            Invoice.community_id == user.community_id
        )
        .first()
    )

    if not invoice:
        raise HTTPException(404, "Invoice not found")

    try:
        payment = process_payment(
            db=db,
            community_id=user.community_id,
            invoice=invoice,
            amount=payload["amount"],
            method=payload["payment_method"],
            paid_by=user.full_name,
            transaction_ref=payload["transaction_ref"]
        )

        db.commit()

    except ValueError as e:
        db.rollback()
        raise HTTPException(400, str(e))

    return {
        "status": "success",
        "payment_id": payment.id,
        "invoice_status": invoice.status,
        "balance_due": float(invoice.balance_due)
    }
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.auth import get_current_user
from app.services.payment_services import process_payment

router = APIRouter(prefix="/payments", tags=["Payments"])

SMTP_CONFIG = {
    "host": "smtp.mailtrap.io",
    "port": 587,
    "user": "your_user",
    "password": "your_pass",
    "from_email": "no-reply@dabukavillage.com"
}
TENANT_LOGO = "/path/to/tenant/logo.png"

@router.post("/pay")
def pay_invoice(invoice_data: dict, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    """
    Processes a payment, generates PDF invoice, and sends notifications.
    """
    try:
        result = process_payment(
            db=db,
            community_id=current_user.community_id,
            invoice_data=invoice_data,
            payment_method=invoice_data.get("method", "cash"),
            smtp_config=SMTP_CONFIG,
            tenant_logo=TENANT_LOGO
        )
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
