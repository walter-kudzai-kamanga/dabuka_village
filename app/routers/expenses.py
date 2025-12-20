from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from uuid import uuid4
from datetime import datetime
from typing import Optional

from app.core.database import SessionLocal
from app.core.tenant import current_tenant
from app.models.expense import Expense

router = APIRouter(
    prefix="/expenses",
    tags=["Expenses"]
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


# -------------------------
# List Expenses
# -------------------------
@router.get(
    "/",
    status_code=status.HTTP_200_OK
)
def list_expenses(
    category: Optional[str] = None,
    db: Session = Depends(get_db)
):
    tenant_id = current_tenant.get()

    query = db.query(Expense).filter(
        Expense.community_id == tenant_id
    )

    if category:
        query = query.filter(Expense.category == category)

    expenses = query.order_by(Expense.created_at.desc()).all()

    return {
        "count": len(expenses),
        "data": [
            {
                "expense_id": exp.id,
                "description": exp.description,
                "category": exp.category,
                "amount": exp.amount,
                "expense_date": exp.expense_date,
                "created_at": exp.created_at
            }
            for exp in expenses
        ]
    }


# -------------------------
# Get Single Expense
# -------------------------
@router.get(
    "/{expense_id}",
    status_code=status.HTTP_200_OK
)
def get_expense(
    expense_id: str,
    db: Session = Depends(get_db)
):
    tenant_id = current_tenant.get()

    expense = (
        db.query(Expense)
        .filter(
            Expense.id == expense_id,
            Expense.community_id == tenant_id
        )
        .first()
    )

    if not expense:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Expense not found"
        )

    return {
        "expense_id": expense.id,
        "description": expense.description,
        "category": expense.category,
        "amount": expense.amount,
        "expense_date": expense.expense_date,
        "created_at": expense.created_at
    }


# -------------------------
# Create Expense
# -------------------------
@router.post(
    "/",
    status_code=status.HTTP_201_CREATED
)
def create_expense(
    description: str,
    category: str,
    amount: float,
    expense_date: Optional[datetime] = None,
    db: Session = Depends(get_db)
):
    tenant_id = current_tenant.get()

    if amount <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Expense amount must be greater than zero"
        )

    expense = Expense(
        id=str(uuid4()),
        community_id=tenant_id,
        description=description,
        category=category,
        amount=amount,
        expense_date=expense_date or datetime.utcnow(),
        created_at=datetime.utcnow()
    )

    db.add(expense)
    db.commit()
    db.refresh(expense)

    return {
        "message": "Expense recorded successfully",
        "expense": {
            "expense_id": expense.id,
            "description": expense.description,
            "category": expense.category,
            "amount": expense.amount,
            "expense_date": expense.expense_date,
            "created_at": expense.created_at
        }
    }


# -------------------------
# Delete Expense (Optional)
# -------------------------
@router.delete(
    "/{expense_id}",
    status_code=status.HTTP_200_OK
)
def delete_expense(
    expense_id: str,
    db: Session = Depends(get_db)
):
    tenant_id = current_tenant.get()

    expense = (
        db.query(Expense)
        .filter(
            Expense.id == expense_id,
            Expense.community_id == tenant_id
        )
        .first()
    )

    if not expense:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Expense not found"
        )

    db.delete(expense)
    db.commit()

    return {
        "message": "Expense deleted successfully",
        "expense_id": expense_id
    }
