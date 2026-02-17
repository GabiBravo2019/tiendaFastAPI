"""
Pydantic schemas for Role validation and serialization.
"""

from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime
from typing import Optional, List
from app.schemas.permission import PermissionResponse


class RoleBase(BaseModel):
    """Base Role schema with common fields"""
    
    name: str = Field(..., min_length=1, max_length=100, description="Role name")
    description: Optional[str] = Field(None, max_length=1000, description="Role description")


class RoleCreate(RoleBase):
    """Schema for creating a new role"""
    
    permission_ids: Optional[List[UUID]] = Field([], description="List of permission IDs to assign")


class RoleUpdate(BaseModel):
    """Schema for updating a role"""
    
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=1000)
    permission_ids: Optional[List[UUID]] = Field(None, description="List of permission IDs to assign")
    is_active: Optional[bool] = Field(None, description="Whether role is active")


class RoleResponse(RoleBase):
    """Schema for role response"""
    
    id: UUID
    permissions: List[PermissionResponse] = []
    is_active: bool
    created_by_id: UUID
    created_at: datetime
    updated_by_id: Optional[UUID] = None
    updated_at: Optional[datetime] = None
    deleted_by_id: Optional[UUID] = None
    deleted_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True
