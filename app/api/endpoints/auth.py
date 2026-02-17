"""
Authentication endpoints.
Handles user login and token refresh.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.cache.redis import get_cache_service, CacheService
from app.services.auth_service import AuthService
from app.services.user_service import UserService
from app.schemas.auth import LoginRequest, TokenResponse, TokenRefreshRequest
from app.core.logger import logger


router = APIRouter(
    prefix="/api/v1/auth",
    tags=["Authentication"]
)


@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    summary="User Login",
    description="Authenticate user with email and password"
)
async def login(
    login_data: LoginRequest,
    db: Session = Depends(get_db),
    cache: CacheService = Depends(get_cache_service)
):
    """
    Login endpoint.
    
    Returns access and refresh tokens on successful authentication.
    
    Args:
        login_data: Email and password
        db: Database session
        cache: Cache service
        
    Returns:
        TokenResponse: Access token, refresh token, and user ID
    """
    user_service = UserService(db, cache)
    auth_service = AuthService(db, cache, user_service)
    
    return await auth_service.login(login_data)


@router.post(
    "/refresh",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    summary="Refresh Token",
    description="Get new access token using refresh token"
)
async def refresh_token(
    refresh_data: TokenRefreshRequest,
    db: Session = Depends(get_db),
    cache: CacheService = Depends(get_cache_service)
):
    """
    Token refresh endpoint.
    
    Generates new access token from valid refresh token.
    
    Args:
        refresh_data: Refresh token
        db: Database session
        cache: Cache service
        
    Returns:
        TokenResponse: New access token and refresh token
    """
    user_service = UserService(db, cache)
    auth_service = AuthService(db, cache, user_service)
    
    return await auth_service.refresh_token(refresh_data.refresh_token)
