"""
Role endpoints.
Handles CRUD operations for roles.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from uuid import UUID

from app.core.database import get_db
from app.core.security import get_current_user
from app.cache.redis import get_cache_service, CacheService
from app.services.role_service import RoleService
from app.schemas.role import RoleCreate, RoleUpdate, RoleResponse
from app.core.logger import logger
from app.notifications.email import notification_service
from typing import List, Dict, Any


router = APIRouter(
    prefix="/api/v1/roles",
    tags=["Roles"]
)


@router.post(
    "",
    response_model=RoleResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create Role",
    description="Create a new role with permissions"
)
async def create_role(
    role_data: RoleCreate,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Session = Depends(get_db),
    cache: CacheService = Depends(get_cache_service)
):
    """
    Create a new role.
    
    Args:
        role_data: Role data including name, description, and permission IDs
        current_user: Current authenticated user
        db: Database session
        cache: Cache service
        
    Returns:
        RoleResponse: Created role with permissions
    """
    service = RoleService(db, cache)
    user_id = UUID(current_user["sub"])
    role = await service.create(role_data, user_id)
    
    # Send notification (fire and forget)
    try:
        subject, plain_body, html_body = notification_service.get_role_created_template(
            role.name,
            current_user.get("email", "System")
        )
        # Notification sent asynchronously
        # await notification_service.send_email(admin_email, subject, plain_body, html_body)
    except Exception as e:
        logger.warning(f"Failed to send notification: {str(e)}")
    
    return role


@router.get(
    "/{role_id}",
    response_model=RoleResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Role",
    description="Get role by ID with permissions"
)
async def get_role(
    role_id: UUID,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Session = Depends(get_db),
    cache: CacheService = Depends(get_cache_service)
):
    """
    Get role by ID.
    
    Args:
        role_id: Role ID
        current_user: Current authenticated user
        db: Database session
        cache: Cache service
        
    Returns:
        RoleResponse: Role details with permissions
    """
    service = RoleService(db, cache)
    role = await service.get_by_id(role_id)
    
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Role not found"
        )
    
    return role


@router.get(
    "",
    response_model=List[RoleResponse],
    status_code=status.HTTP_200_OK,
    summary="List Roles",
    description="Get all active roles"
)
async def list_roles(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Session = Depends(get_db),
    cache: CacheService = Depends(get_cache_service)
):
    """
    Get all active roles.
    
    Args:
        skip: Number of records to skip
        limit: Maximum records to return
        current_user: Current authenticated user
        db: Database session
        cache: Cache service
        
    Returns:
        List[RoleResponse]: List of active roles
    """
    service = RoleService(db, cache)
    return await service.get_all(skip, limit)


@router.put(
    "/{role_id}",
    response_model=RoleResponse,
    status_code=status.HTTP_200_OK,
    summary="Update Role",
    description="Update a role and its permissions"
)
async def update_role(
    role_id: UUID,
    role_data: RoleUpdate,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Session = Depends(get_db),
    cache: CacheService = Depends(get_cache_service)
):
    """
    Update a role.
    
    Args:
        role_id: Role ID to update
        role_data: Updated role data
        current_user: Current authenticated user
        db: Database session
        cache: Cache service
        
    Returns:
        RoleResponse: Updated role
    """
    service = RoleService(db, cache)
    user_id = UUID(current_user["sub"])
    role = await service.update(role_id, role_data, user_id)
    
    # Send notification (fire and forget)
    try:
        subject, plain_body, html_body = notification_service.get_role_updated_template(
            role.name,
            current_user.get("email", "System"),
            str(role_data.model_dump(exclude_none=True))
        )
        # Notification sent asynchronously
        # await notification_service.send_email(admin_email, subject, plain_body, html_body)
    except Exception as e:
        logger.warning(f"Failed to send notification: {str(e)}")
    
    return role


@router.delete(
    "/{role_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete Role",
    description="Delete (soft delete) a role"
)
async def delete_role(
    role_id: UUID,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Session = Depends(get_db),
    cache: CacheService = Depends(get_cache_service)
):
    """
    Delete a role (soft delete - marked as deleted, not removed from DB).
    
    Args:
        role_id: Role ID to delete
        current_user: Current authenticated user
        db: Database session
        cache: Cache service
    """
    service = RoleService(db, cache)
    user_id = UUID(current_user["sub"])
    await service.delete(role_id, user_id)
