from sqlalchemy import Column, String, DateTime, Boolean, Enum
from sqlalchemy.sql import func
from app.core.database import Base
import enum


# -------------------------
# ENUMS
# -------------------------
class UserRole(str, enum.Enum):
    ADMIN = "admin"
    RESIDENT = "resident"
    MANAGER = "manager"


# -------------------------
# USER MODEL
# -------------------------
class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True)

    # ---------------------
    # Personal Info
    # ---------------------
    full_name = Column(String, nullable=False)
    username = Column(String, unique=True, nullable=False)
    email = Column(String, unique=True, nullable=False)
    hashed_password = Column(String, nullable=False)

    # ---------------------
    # Multi-Tenant
    # ---------------------
    community_id = Column(String, nullable=False)  # Dabuka Village community ID

    # ---------------------
    # Roles & Status
    # ---------------------
    role = Column(Enum(UserRole, name="user_role_enum"), default=UserRole.RESIDENT)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)

    # ---------------------
    # Timestamps
    # ---------------------
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )
