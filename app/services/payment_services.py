import uuid
from sqlalchemy.orm import Session
from app.models.payment import Payment
from app.services.accounting import record_transaction
from app.services.pdf_service import PDFInvoice
from app.services.notifications import notify_invoice_due

def process_payment(db: Session, community_id: str, invoice_data: dict, payment_method: str, smtp_config: dict, tenant_logo: str):
    """
    Full workflow:
    1. Record Payment
    2. Create double-entry accounting
    3. Generate PDF invoice
    4. Send notifications
    """
    # ------------------------
    # 1. Record Payment
    # ------------------------
    payment = Payment(
        id=str(uuid.uuid4()),
        community_id=community_id,
        invoice_id=invoice_data["invoice_id"],
        amount=invoice_data["amount"],
        method=payment_method,
        status="completed"
    )
    db.add(payment)
    db.commit()
    db.refresh(payment)

    # ------------------------
    # 2. Double-entry accounting
    # Debit: Cash/Bank | Credit: Revenue/Invoice
    # ------------------------
    record_transaction(
        db=db,
        community_id=community_id,
        description=f"Payment for invoice {invoice_data['invoice_id']}",
        debit_account="Cash/Bank",
        credit_account="Revenue",
        amount=invoice_data["amount"]
    )

    # ------------------------
    # 3. Generate PDF Invoice with tenant branding
    # ------------------------
    pdf_path = f"/tmp/invoice_{invoice_data['invoice_id']}.pdf"
    pdf = PDFInvoice(tenant_name=community_id, logo_path=tenant_logo)
    pdf.generate_invoice(invoice_data, pdf_path)

    # ------------------------
    # 4. Send notifications
    # ------------------------
    notify_invoice_due(
        user_email=invoice_data["email"],
        user_phone=invoice_data["phone"],
        invoice_data=invoice_data,
        smtp_config=smtp_config
    )

    return {
        "payment_id": payment.id,
        "pdf_path": pdf_path,
        "status": "completed"
    }
