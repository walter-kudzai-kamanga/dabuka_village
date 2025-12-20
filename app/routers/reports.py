from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import date
from typing import Optional

from app.core.database import SessionLocal
from app.core.tenant import current_tenant
from app.models.invoice import Invoice
from app.models.payment import Payment
from app.models.expense import Expense
from app.models.property import Property

router = APIRouter(
    prefix="/reports",
    tags=["Reports"]
)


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
# 1️⃣ FINANCIAL SUMMARY REPORT
# ======================================================
@router.get(
    "/financial-summary",
    status_code=status.HTTP_200_OK
)
def financial_summary(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db)
):
    tenant_id = current_tenant.get()

    # -------- INCOME --------
    income_query = (
        db.query(func.coalesce(func.sum(Payment.amount), 0))
        .filter(Payment.community_id == tenant_id)
    )

    # -------- EXPENSES --------
    expense_query = (
        db.query(func.coalesce(func.sum(Expense.amount), 0))
        .filter(Expense.community_id == tenant_id)
    )

    if start_date:
        income_query = income_query.filter(Payment.created_at >= start_date)
        expense_query = expense_query.filter(Expense.expense_date >= start_date)

    if end_date:
        income_query = income_query.filter(Payment.created_at <= end_date)
        expense_query = expense_query.filter(Expense.expense_date <= end_date)

    total_income = income_query.scalar()
    total_expenses = expense_query.scalar()

    return {
        "period": {
            "start_date": start_date,
            "end_date": end_date
        },
        "summary": {
            "total_income": float(total_income),
            "total_expenses": float(total_expenses),
            "net_balance": float(total_income - total_expenses)
        }
    }


# ======================================================
# 2️⃣ OUTSTANDING INVOICES REPORT
# ======================================================
@router.get(
    "/outstanding-invoices",
    status_code=status.HTTP_200_OK
)
def outstanding_invoices(
    db: Session = Depends(get_db)
):
    tenant_id = current_tenant.get()

    invoices = (
        db.query(Invoice)
        .filter(
            Invoice.community_id == tenant_id,
            Invoice.status == "unpaid"
        )
        .all()
    )

    total_outstanding = sum(inv.amount for inv in invoices)

    return {
        "count": len(invoices),
        "total_outstanding": total_outstanding,
        "invoices": [
            {
                "invoice_id": inv.id,
                "property_id": inv.property_id,
                "amount": inv.amount,
                "created_at": inv.created_at
            }
            for inv in invoices
        ]
    }


# ======================================================
# 3️⃣ PROPERTY BALANCE REPORT
# ======================================================
@router.get(
    "/property-balances",
    status_code=status.HTTP_200_OK
)
def property_balances(
    db: Session = Depends(get_db)
):
    tenant_id = current_tenant.get()

    properties = (
        db.query(Property)
        .filter(Property.community_id == tenant_id)
        .all()
    )

    report = []

    for prop in properties:
        invoiced = (
            db.query(func.coalesce(func.sum(Invoice.amount), 0))
            .filter(
                Invoice.property_id == prop.id,
                Invoice.community_id == tenant_id
            )
            .scalar()
        )

        paid = (
            db.query(func.coalesce(func.sum(Payment.amount), 0))
            .filter(
                Payment.property_id == prop.id,
                Payment.community_id == tenant_id
            )
            .scalar()
        )

        report.append({
            "property_id": prop.id,
            "unit_number": prop.unit_number,
            "total_invoiced": float(invoiced),
            "total_paid": float(paid),
            "balance": float(invoiced - paid)
        })

    return {
        "count": len(report),
        "properties": report
    }


# ======================================================
# 4️⃣ PAYMENT VS EXPENSE TREND (BASIC)
# ======================================================
@router.get(
    "/cashflow",
    status_code=status.HTTP_200_OK
)
def cashflow_report(
    db: Session = Depends(get_db)
):
    tenant_id = current_tenant.get()

    payments = (
        db.query(
            func.date(Payment.created_at).label("date"),
            func.sum(Payment.amount).label("total")
        )
        .filter(Payment.community_id == tenant_id)
        .group_by(func.date(Payment.created_at))
        .all()
    )

    expenses = (
        db.query(
            func.date(Expense.expense_date).label("date"),
            func.sum(Expense.amount).label("total")
        )
        .filter(Expense.community_id == tenant_id)
        .group_by(func.date(Expense.expense_date))
        .all()
    )

    return {
        "payments": [
            {"date": p.date, "total": float(p.total)}
            for p in payments
        ],
        "expenses": [
            {"date": e.date, "total": float(e.total)}
            for e in expenses
        ]
    }
