from sqlalchemy import Column, String, Integer
from app.core.database import Base

class Subscription(Base):
    __tablename__ = "subscriptions"
    id = Column(String, primary_key=True)
    tenant_id = Column(String, index=True)
    plan = Column(String)
    invoice_limit = Column(Integer)
    invoices_used = Column(Integer, default=0)
