from sqlalchemy import Column, String, Float
from app.core.database import Base

class Invoice(Base):
    __tablename__ = "invoices"
    id = Column(String, primary_key=True)
    tenant_id = Column(String, index=True)
    total = Column(Float)
