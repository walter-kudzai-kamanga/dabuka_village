from sqlalchemy import Column, String, JSON
from app.core.database import Base

class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(String, primary_key=True)
    entity = Column(String)
    diff = Column(JSON)
