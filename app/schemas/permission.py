"""
Pydantic schemas for Permission validation and serialization.
"""

from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime
from typing import Optional


class PermissionBase(BaseModel):
    """Base Permission schema with common fields"""
    
    name: str = Field(..., min_length=1, max_length=100, description="Permission name")
    code: str = Field(..., min_length=1, max_length=100, description="Unique permission code")
    description: Optional[str] = Field(None, max_length=1000, description="Permission description")


class PermissionCreate(PermissionBase):
    """Schema for creating a new permission"""
    pass


class PermissionUpdate(BaseModel):
    """Schema for updating a permission"""
    
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=1000)
    is_active: Optional[bool] = Field(None, description="Whether permission is active")


class PermissionResponse(PermissionBase):
    """Schema for permission response"""
    
    id: UUID
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True
