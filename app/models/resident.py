from sqlalchemy import Column, String, ForeignKey, DateTime, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base

class Resident(Base):
    __tablename__ = "residents"

    id = Column(String, primary_key=True)
    full_name = Column(String, nullable=False)
    email = Column(String, nullable=True)
    phone_number = Column(String, nullable=True)

    # Tenant
  
    # Tenant relationship
    tenant_id = Column(String, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    tenant = relationship("Tenant", back_populates="residents")
    # Foreign Keys
    property_id = Column(String, ForeignKey("properties.id", ondelete="SET NULL"), nullable=True)

    # Relationships
    property = relationship("Property", back_populates="residents", lazy="selectin")
    # Ownership status (true if owns the property, false if tenant)
    owns_property = Column(Boolean, default=False)

    # Audit
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
