from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime
from enum import Enum

class UserRole(str, Enum):
    ADMIN = "admin"
    RESIDENT = "resident"
    MANAGER = "manager"

class Token(BaseModel):
    access_token: str
    token_type: str
    expires_in: int
    refresh_token: str
    username: str
    community_id: str

class TokenData(BaseModel):
    id: Optional[str] = None
    tenant_id: Optional[str] = None

class UserBase(BaseModel):
    email: EmailStr
    username: str
    full_name: str
    role: UserRole = UserRole.RESIDENT

class UserCreate(UserBase):
    password: str = Field(..., min_length=8)
    community_id: str

class UserInDB(UserBase):
    id: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class UserLogin(BaseModel):
    email: EmailStr
    password: str
    community_id: str

class UserResponse(UserBase):
    id: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
