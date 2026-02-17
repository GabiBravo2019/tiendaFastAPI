"""
Permission endpoints.
Handles CRUD operations for permissions.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from uuid import UUID

from app.core.database import get_db
from app.core.security import get_current_user
from app.cache.redis import get_cache_service, CacheService
from app.services.permission_service import PermissionService
from app.schemas.permission import PermissionCreate, PermissionUpdate, PermissionResponse
from app.core.logger import logger
from typing import List, Dict, Any


router = APIRouter(
    prefix="/api/v1/permissions",
    tags=["Permissions"]
)


@router.post(
    "",
    response_model=PermissionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create Permission",
    description="Create a new permission"
)
async def create_permission(
    permission_data: PermissionCreate,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Session = Depends(get_db),
    cache: CacheService = Depends(get_cache_service)
):
    """
    Create a new permission.
    
    Args:
        permission_data: Permission data
        current_user: Current authenticated user
        db: Database session
        cache: Cache service
        
    Returns:
        PermissionResponse: Created permission
    """
    service = PermissionService(db, cache)
    user_id = UUID(current_user["sub"])
    return await service.create(permission_data, user_id)


@router.get(
    "/{permission_id}",
    response_model=PermissionResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Permission",
    description="Get permission by ID"
)
async def get_permission(
    permission_id: UUID,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Session = Depends(get_db),
    cache: CacheService = Depends(get_cache_service)
):
    """
    Get permission by ID.
    
    Args:
        permission_id: Permission ID
        current_user: Current authenticated user
        db: Database session
        cache: Cache service
        
    Returns:
        PermissionResponse: Permission details
    """
    service = PermissionService(db, cache)
    permission = await service.get_by_id(permission_id)
    
    if not permission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Permission not found"
        )
    
    return permission


@router.get(
    "",
    response_model=List[PermissionResponse],
    status_code=status.HTTP_200_OK,
    summary="List Permissions",
    description="Get all active permissions"
)
async def list_permissions(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Session = Depends(get_db),
    cache: CacheService = Depends(get_cache_service)
):
    """
    Get all active permissions.
    
    Args:
        skip: Number of records to skip
        limit: Maximum records to return
        current_user: Current authenticated user
        db: Database session
        cache: Cache service
        
    Returns:
        List[PermissionResponse]: List of permissions
    """
    service = PermissionService(db, cache)
    return await service.get_all(skip, limit)


@router.put(
    "/{permission_id}",
    response_model=PermissionResponse,
    status_code=status.HTTP_200_OK,
    summary="Update Permission",
    description="Update a permission"
)
async def update_permission(
    permission_id: UUID,
    permission_data: PermissionUpdate,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Session = Depends(get_db),
    cache: CacheService = Depends(get_cache_service)
):
    """
    Update a permission.
    
    Args:
        permission_id: Permission ID to update
        permission_data: Updated permission data
        current_user: Current authenticated user
        db: Database session
        cache: Cache service
        
    Returns:
        PermissionResponse: Updated permission
    """
    service = PermissionService(db, cache)
    user_id = UUID(current_user["sub"])
    return await service.update(permission_id, permission_data, user_id)


@router.delete(
    "/{permission_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete Permission",
    description="Delete a permission"
)
async def delete_permission(
    permission_id: UUID,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Session = Depends(get_db),
    cache: CacheService = Depends(get_cache_service)
):
    """
    Delete a permission.
    
    Args:
        permission_id: Permission ID to delete
        current_user: Current authenticated user
        db: Database session
        cache: Cache service
    """
    service = PermissionService(db, cache)
    user_id = UUID(current_user["sub"])
    await service.delete(permission_id, user_id)
