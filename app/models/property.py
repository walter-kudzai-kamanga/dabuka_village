from sqlalchemy import Column, String, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base

class Property(Base):
    __tablename__ = "properties"

    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    address = Column(String, nullable=True)

    # Tenant
    community_id = Column(String, nullable=False, index=True)

    # Foreign Keys
    owner_id = Column(String, ForeignKey("owners.id", ondelete="SET NULL"), nullable=True)

    # Relationships
    owner = relationship("Owner", back_populates="properties")
    residents = relationship("Resident", back_populates="property", cascade="all, delete-orphan", lazy="selectin")
    # Audit
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
