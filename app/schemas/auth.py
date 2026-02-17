"""
Pydantic schemas for Authentication validation and serialization.
"""

from pydantic import BaseModel, Field, EmailStr
from uuid import UUID
from typing import Optional


class LoginRequest(BaseModel):
    """Schema for login request"""
    
    email: EmailStr = Field(..., description="User email")
    password: str = Field(..., min_length=1, description="User password")


class TokenResponse(BaseModel):
    """Schema for token response"""
    
    access_token: str = Field(..., description="JWT access token")
    refresh_token: str = Field(..., description="JWT refresh token")
    token_type: str = Field(default="bearer", description="Token type")
    user_id: UUID = Field(..., description="User ID")


class TokenRefreshRequest(BaseModel):
    """Schema for token refresh request"""
    
    refresh_token: str = Field(..., description="Valid refresh token")


class CurrentUserResponse(BaseModel):
    """Schema for current user response"""
    
    id: UUID
    email: EmailStr
    username: str
    full_name: str
    
    class Config:
        from_attributes = True
