"""
User endpoints.
Handles CRUD operations for users.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from uuid import UUID

from app.core.database import get_db
from app.core.security import get_current_user
from app.cache.redis import get_cache_service, CacheService
from app.services.user_service import UserService
from app.schemas.user import UserCreate, UserUpdate, UserResponse
from app.schemas.auth import CurrentUserResponse
from app.core.logger import logger
from app.notifications.email import notification_service
from typing import List, Dict, Any


router = APIRouter(
    prefix="/api/v1/users",
    tags=["Users"]
)


@router.post(
    "",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create User",
    description="Create a new user with roles"
)
async def create_user(
    user_data: UserCreate,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Session = Depends(get_db),
    cache: CacheService = Depends(get_cache_service)
):
    """
    Create a new user.
    
    Args:
        user_data: User data including email, username, full name, password, and role IDs
        current_user: Current authenticated user
        db: Database session
        cache: Cache service
        
    Returns:
        UserResponse: Created user with roles
    """
    service = UserService(db, cache)
    user_id = UUID(current_user["sub"])
    user = await service.create(user_data, user_id)
    
    # Send welcome notification (fire and forget)
    try:
        subject, plain_body, html_body = notification_service.get_user_created_template(
            user.email,
            current_user.get("email", "System")
        )
        # Notification sent asynchronously (can be scheduled)
        # await notification_service.send_email(user.email, subject, plain_body, html_body)
    except Exception as e:
        logger.warning(f"Failed to send welcome notification: {str(e)}")
    
    return user


@router.get(
    "/me",
    response_model=CurrentUserResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Current User",
    description="Get current authenticated user information"
)
async def get_current_user_info(
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Session = Depends(get_db),
    cache: CacheService = Depends(get_cache_service)
):
    """
    Get current user information.
    
    Args:
        current_user: Current authenticated user
        db: Database session
        cache: Cache service
        
    Returns:
        CurrentUserResponse: Current user information
    """
    service = UserService(db, cache)
    user_id = UUID(current_user["sub"])
    
    user = await service.get_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return CurrentUserResponse(
        id=user.id,
        email=user.email,
        username=user.username,
        full_name=user.full_name
    )


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Get User",
    description="Get user by ID with roles"
)
async def get_user(
    user_id: UUID,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Session = Depends(get_db),
    cache: CacheService = Depends(get_cache_service)
):
    """
    Get user by ID.
    
    Args:
        user_id: User ID
        current_user: Current authenticated user
        db: Database session
        cache: Cache service
        
    Returns:
        UserResponse: User details with roles
    """
    service = UserService(db, cache)
    user = await service.get_by_id(user_id)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return user


@router.get(
    "",
    response_model=List[UserResponse],
    status_code=status.HTTP_200_OK,
    summary="List Users",
    description="Get all active users"
)
async def list_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Session = Depends(get_db),
    cache: CacheService = Depends(get_cache_service)
):
    """
    Get all active users.
    
    Args:
        skip: Number of records to skip
        limit: Maximum records to return
        current_user: Current authenticated user
        db: Database session
        cache: Cache service
        
    Returns:
        List[UserResponse]: List of active users
    """
    service = UserService(db, cache)
    return await service.get_all(skip, limit)


@router.put(
    "/{user_id}",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Update User",
    description="Update a user and their roles"
)
async def update_user(
    user_id: UUID,
    user_data: UserUpdate,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Session = Depends(get_db),
    cache: CacheService = Depends(get_cache_service)
):
    """
    Update a user.
    
    Args:
        user_id: User ID to update
        user_data: Updated user data
        current_user: Current authenticated user
        db: Database session
        cache: Cache service
        
    Returns:
        UserResponse: Updated user
    """
    service = UserService(db, cache)
    current_user_id = UUID(current_user["sub"])
    return await service.update(user_id, user_data, current_user_id)


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete User",
    description="Delete (soft delete) a user"
)
async def delete_user(
    user_id: UUID,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Session = Depends(get_db),
    cache: CacheService = Depends(get_cache_service)
):
    """
    Delete a user (soft delete - marked as deleted, not removed from DB).
    
    Args:
        user_id: User ID to delete
        current_user: Current authenticated user
        db: Database session
        cache: Cache service
    """
    service = UserService(db, cache)
    current_user_id = UUID(current_user["sub"])
    await service.delete(user_id, current_user_id)
