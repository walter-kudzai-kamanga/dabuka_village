from sqlalchemy.orm import Session
from app.models.accounting import AccountingEntry
import uuid

def record_transaction(db: Session, community_id: str, description: str, debit_account: str, credit_account: str, amount: float):
    entry = AccountingEntry(
        id=str(uuid.uuid4()),
        community_id=community_id,
        description=description,
        debit_account=debit_account,
        credit_account=credit_account,
        amount=amount
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry
