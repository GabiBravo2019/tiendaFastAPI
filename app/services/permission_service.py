"""
Permission Service for managing permissions.
Implements business logic for permission operations.
"""

from uuid import UUID
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException, status

from app.models import Permission
from app.schemas.permission import PermissionCreate, PermissionUpdate, PermissionResponse
from app.core.logger import logger, audit_logger
from app.cache.redis import CacheService


class PermissionService:
    """
    Service layer for permission management.
    Implements CRUD operations with business logic and caching.
    """
    
    CACHE_KEY_PREFIX = "permissions:"
    CACHE_TTL = 3600  # 1 hour
    
    def __init__(self, db: Session, cache: CacheService):
        """
        Initialize PermissionService.
        
        Args:
            db: Database session
            cache: Cache service instance
        """
        self.db = db
        self.cache = cache
    
    async def create(
        self,
        permission_data: PermissionCreate,
        current_user_id: UUID
    ) -> PermissionResponse:
        """
        Create a new permission.
        
        Args:
            permission_data: Permission data to create
            current_user_id: ID of user creating the permission
            
        Returns:
            PermissionResponse: Created permission
            
        Raises:
            HTTPException: If permission already exists
        """
        try:
            # Check if permission already exists
            existing = self.db.query(Permission).filter(
                Permission.code == permission_data.code
            ).first()
            
            if existing:
                logger.warning(
                    f"Permission creation failed: "
                    f"Permission with code '{permission_data.code}' already exists"
                )
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Permission with code '{permission_data.code}' already exists"
                )
            
            # Create permission
            permission = Permission(
                name=permission_data.name,
                code=permission_data.code,
                description=permission_data.description
            )
            
            self.db.add(permission)
            self.db.commit()
            self.db.refresh(permission)
            
            # Log creation
            audit_logger.log_create(
                "Permission",
                str(permission.id),
                str(current_user_id),
                f"Name: {permission.name}, Code: {permission.code}"
            )
            
            # Invalidate cache
            await self.cache.delete(f"{self.CACHE_KEY_PREFIX}all")
            
            logger.info(f"Permission created: {permission.id}")
            return PermissionResponse.from_orm(permission)
        
        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error creating permission: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error creating permission"
            )
    
    async def get_by_id(self, permission_id: UUID) -> Optional[PermissionResponse]:
        """
        Get permission by ID with cache.
        
        Args:
            permission_id: Permission ID
            
        Returns:
            PermissionResponse or None
        """
        cache_key = f"{self.CACHE_KEY_PREFIX}{permission_id}"
        
        # Try cache first
        cached = await self.cache.get(cache_key)
        if cached:
            logger.debug(f"Permission {permission_id} retrieved from cache")
            return PermissionResponse(**cached)
        
        # Query database
        permission = self.db.query(Permission).filter(
            Permission.id == permission_id
        ).first()
        
        if not permission:
            return None
        
        # Cache result
        response = PermissionResponse.from_orm(permission)
        await self.cache.set(cache_key, response.model_dump(), self.CACHE_TTL)
        
        return response
    
    async def get_all(self, skip: int = 0, limit: int = 100) -> List[PermissionResponse]:
        """
        Get all active permissions.
        
        Args:
            skip: Number of records to skip
            limit: Maximum records to return
            
        Returns:
            List of permissions
        """
        cache_key = f"{self.CACHE_KEY_PREFIX}all"
        
        # Try cache first
        cached = await self.cache.get(cache_key)
        if cached:
            logger.debug("Permissions list retrieved from cache")
            return [PermissionResponse(**p) for p in cached]
        
        # Query database
        permissions = self.db.query(Permission).filter(
            Permission.is_active == True
        ).offset(skip).limit(limit).all()
        
        # Cache result
        responses = [PermissionResponse.from_orm(p) for p in permissions]
        await self.cache.set(cache_key, [r.model_dump() for r in responses], self.CACHE_TTL)
        
        return responses
    
    async def update(
        self,
        permission_id: UUID,
        permission_data: PermissionUpdate,
        current_user_id: UUID
    ) -> PermissionResponse:
        """
        Update a permission.
        
        Args:
            permission_id: Permission ID to update
            permission_data: Updated permission data
            current_user_id: ID of user updating the permission
            
        Returns:
            PermissionResponse: Updated permission
            
        Raises:
            HTTPException: If permission not found
        """
        try:
            permission = self.db.query(Permission).filter(
                Permission.id == permission_id
            ).first()
            
            if not permission:
                logger.warning(f"Permission not found: {permission_id}")
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Permission not found"
                )
            
            # Update fields
            if permission_data.name:
                permission.name = permission_data.name
            if permission_data.description is not None:
                permission.description = permission_data.description
            if permission_data.is_active is not None:
                permission.is_active = permission_data.is_active
            
            self.db.commit()
            self.db.refresh(permission)
            
            # Log update
            audit_logger.log_update(
                "Permission",
                str(permission_id),
                str(current_user_id),
                str(permission_data.model_dump(exclude_none=True))
            )
            
            # Invalidate cache
            await self.cache.delete(f"{self.CACHE_KEY_PREFIX}{permission_id}")
            await self.cache.delete(f"{self.CACHE_KEY_PREFIX}all")
            
            logger.info(f"Permission updated: {permission_id}")
            return PermissionResponse.from_orm(permission)
        
        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error updating permission: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error updating permission"
            )
    
    async def delete(
        self,
        permission_id: UUID,
        current_user_id: UUID
    ) -> None:
        """
        Delete a permission.
        
        Args:
            permission_id: Permission ID to delete
            current_user_id: ID of user deleting the permission
            
        Raises:
            HTTPException: If permission not found
        """
        try:
            permission = self.db.query(Permission).filter(
                Permission.id == permission_id
            ).first()
            
            if not permission:
                logger.warning(f"Permission not found: {permission_id}")
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Permission not found"
                )
            
            self.db.delete(permission)
            self.db.commit()
            
            # Log deletion
            audit_logger.log_delete(
                "Permission",
                str(permission_id),
                str(current_user_id),
                f"Permission: {permission.name}"
            )
            
            # Invalidate cache
            await self.cache.delete(f"{self.CACHE_KEY_PREFIX}{permission_id}")
            await self.cache.delete(f"{self.CACHE_KEY_PREFIX}all")
            
            logger.info(f"Permission deleted: {permission_id}")
        
        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error deleting permission: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error deleting permission"
            )
