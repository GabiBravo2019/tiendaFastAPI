"""
Pydantic schemas for User validation and serialization.
"""

from pydantic import BaseModel, Field, EmailStr
from uuid import UUID
from datetime import datetime
from typing import Optional, List
from app.schemas.role import RoleResponse


class UserBase(BaseModel):
    """Base User schema with common fields"""
    
    email: EmailStr = Field(..., description="User email address")
    username: str = Field(..., min_length=1, max_length=100, description="Username")
    full_name: str = Field(..., min_length=1, max_length=255, description="Full name")


class UserCreate(UserBase):
    """Schema for creating a new user"""
    
    password: str = Field(..., min_length=8, description="Password (minimum 8 characters)")
    role_ids: Optional[List[UUID]] = Field([], description="List of role IDs to assign")


class UserUpdate(BaseModel):
    """Schema for updating a user"""
    
    email: Optional[EmailStr] = None
    username: Optional[str] = Field(None, min_length=1, max_length=100)
    full_name: Optional[str] = Field(None, min_length=1, max_length=255)
    password: Optional[str] = Field(None, min_length=8, description="New password")
    role_ids: Optional[List[UUID]] = Field(None, description="List of role IDs to assign")
    is_active: Optional[bool] = Field(None, description="Whether user is active")


class UserResponse(UserBase):
    """Schema for user response"""
    
    id: UUID
    roles: List[RoleResponse] = []
    is_active: bool
    last_login: Optional[datetime] = None
    created_by_id: UUID
    created_at: datetime
    updated_by_id: Optional[UUID] = None
    updated_at: Optional[datetime] = None
    deleted_by_id: Optional[UUID] = None
    deleted_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True
