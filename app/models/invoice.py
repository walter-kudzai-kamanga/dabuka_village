from sqlalchemy import Column, String, Float, Date, JSON, ForeignKey
from sqlalchemy.orm import relationship
from datetime import date
from app.core.database import Base

class Invoice(Base):
    __tablename__ = "invoices"
    
    id = Column(String, primary_key=True)
    tenant_id = Column(String, ForeignKey('tenants.id', ondelete='CASCADE'), index=True, nullable=False)
    date = Column(Date, nullable=False, default=date.today)
    due_date = Column('due_date', Date, nullable=False)
    amount = Column(Float, nullable=False)
    status = Column(String(20), nullable=False, default='unpaid')
    description = Column(String(500), nullable=False)
    paid_date = Column('paid_date', Date, nullable=True)
    items = Column(JSON, nullable=False, default=list)
    
    # Relationships
    tenant = relationship("Tenant", back_populates="invoices")
    
    def __repr__(self):
        return f"<Invoice {self.id} - {self.description}>"
