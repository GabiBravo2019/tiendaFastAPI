"""
Role Service for managing roles.
Implements business logic for role operations.
"""

from uuid import UUID
from typing import List, Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from datetime import datetime

from app.models import Role, Permission, AuditLog
from app.schemas.role import RoleCreate, RoleUpdate, RoleResponse
from app.core.logger import logger, audit_logger
from app.cache.redis import CacheService
import json


class RoleService:
    """
    Service layer for role management.
    Implements CRUD operations with business logic, caching, and audit trail.
    """
    
    CACHE_KEY_PREFIX = "roles:"
    CACHE_TTL = 3600  # 1 hour
    
    def __init__(self, db: Session, cache: CacheService):
        """
        Initialize RoleService.
        
        Args:
            db: Database session
            cache: Cache service instance
        """
        self.db = db
        self.cache = cache
    
    async def create(
        self,
        role_data: RoleCreate,
        current_user_id: UUID
    ) -> RoleResponse:
        """
        Create a new role with permissions.
        
        Args:
            role_data: Role data to create
            current_user_id: ID of user creating the role
            
        Returns:
            RoleResponse: Created role
            
        Raises:
            HTTPException: If role already exists or permissions not found
        """
        try:
            # Check if role already exists
            existing = self.db.query(Role).filter(
                Role.name == role_data.name
            ).first()
            
            if existing:
                logger.warning(
                    f"Role creation failed: Role '{role_data.name}' already exists"
                )
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Role '{role_data.name}' already exists"
                )
            
            # Fetch permissions if provided
            permissions = []
            if role_data.permission_ids:
                permissions = self.db.query(Permission).filter(
                    Permission.id.in_(role_data.permission_ids)
                ).all()
                
                if len(permissions) != len(role_data.permission_ids):
                    logger.warning(
                        f"Role creation failed: Some permissions not found"
                    )
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Some permissions not found"
                    )
            
            # Create role
            role = Role(
                name=role_data.name,
                description=role_data.description,
                created_by_id=current_user_id,
                permissions=permissions
            )
            
            self.db.add(role)
            self.db.commit()
            self.db.refresh(role)
            
            # Log creation
            audit_logger.log_create(
                "Role",
                str(role.id),
                str(current_user_id),
                f"Name: {role.name}, Permissions: {len(permissions)}"
            )
            
            # Invalidate cache
            await self.cache.delete(f"{self.CACHE_KEY_PREFIX}all")
            
            logger.info(f"Role created: {role.id}")
            return RoleResponse.from_orm(role)
        
        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error creating role: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error creating role"
            )
    
    async def get_by_id(self, role_id: UUID) -> Optional[RoleResponse]:
        """
        Get role by ID with cache.
        
        Args:
            role_id: Role ID
            
        Returns:
            RoleResponse or None
        """
        cache_key = f"{self.CACHE_KEY_PREFIX}{role_id}"
        
        # Try cache first
        cached = await self.cache.get(cache_key)
        if cached:
            logger.debug(f"Role {role_id} retrieved from cache")
            return RoleResponse(**cached)
        
        # Query database
        role = self.db.query(Role).filter(
            Role.id == role_id
        ).first()
        
        if not role:
            return None
        
        # Cache result
        response = RoleResponse.from_orm(role)
        await self.cache.set(cache_key, response.model_dump(), self.CACHE_TTL)
        
        return response
    
    async def get_all(self, skip: int = 0, limit: int = 100) -> List[RoleResponse]:
        """
        Get all active roles.
        
        Args:
            skip: Number of records to skip
            limit: Maximum records to return
            
        Returns:
            List of roles
        """
        cache_key = f"{self.CACHE_KEY_PREFIX}all"
        
        # Try cache first
        cached = await self.cache.get(cache_key)
        if cached:
            logger.debug("Roles list retrieved from cache")
            return [RoleResponse(**r) for r in cached]
        
        # Query database
        roles = self.db.query(Role).filter(
            Role.is_active == True,
            Role.deleted_at == None
        ).offset(skip).limit(limit).all()
        
        # Cache result
        responses = [RoleResponse.from_orm(r) for r in roles]
        await self.cache.set(cache_key, [r.model_dump() for r in responses], self.CACHE_TTL)
        
        return responses
    
    async def update(
        self,
        role_id: UUID,
        role_data: RoleUpdate,
        current_user_id: UUID
    ) -> RoleResponse:
        """
        Update a role.
        
        Args:
            role_id: Role ID to update
            role_data: Updated role data
            current_user_id: ID of user updating the role
            
        Returns:
            RoleResponse: Updated role
            
        Raises:
            HTTPException: If role not found
        """
        try:
            role = self.db.query(Role).filter(
                Role.id == role_id
            ).first()
            
            if not role:
                logger.warning(f"Role not found: {role_id}")
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Role not found"
                )
            
            # Store old values for audit
            old_values = {
                "name": role.name,
                "description": role.description,
                "is_active": role.is_active,
                "permissions": [str(p.id) for p in role.permissions]
            }
            
            # Update fields
            if role_data.name:
                role.name = role_data.name
            if role_data.description is not None:
                role.description = role_data.description
            if role_data.is_active is not None:
                role.is_active = role_data.is_active
            
            # Update permissions if provided
            if role_data.permission_ids is not None:
                permissions = self.db.query(Permission).filter(
                    Permission.id.in_(role_data.permission_ids)
                ).all()
                
                if len(permissions) != len(role_data.permission_ids):
                    logger.warning(f"Role update failed: Some permissions not found")
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Some permissions not found"
                    )
                
                role.permissions = permissions
            
            role.updated_by_id = current_user_id
            role.updated_at = datetime.utcnow()
            
            self.db.commit()
            self.db.refresh(role)
            
            # Store new values for audit
            new_values = {
                "name": role.name,
                "description": role.description,
                "is_active": role.is_active,
                "permissions": [str(p.id) for p in role.permissions]
            }
            
            # Log update
            audit_logger.log_update(
                "Role",
                str(role_id),
                str(current_user_id),
                f"Changes: {role_data.model_dump(exclude_none=True)}"
            )
            
            # Invalidate cache
            await self.cache.delete(f"{self.CACHE_KEY_PREFIX}{role_id}")
            await self.cache.delete(f"{self.CACHE_KEY_PREFIX}all")
            
            logger.info(f"Role updated: {role_id}")
            return RoleResponse.from_orm(role)
        
        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error updating role: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error updating role"
            )
    
    async def delete(
        self,
        role_id: UUID,
        current_user_id: UUID
    ) -> None:
        """
        Soft delete a role (mark as deleted, don't remove from DB for audit trail).
        
        Args:
            role_id: Role ID to delete
            current_user_id: ID of user deleting the role
            
        Raises:
            HTTPException: If role not found
        """
        try:
            role = self.db.query(Role).filter(
                Role.id == role_id
            ).first()
            
            if not role:
                logger.warning(f"Role not found: {role_id}")
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Role not found"
                )
            
            # Soft delete
            role.deleted_by_id = current_user_id
            role.deleted_at = datetime.utcnow()
            role.is_active = False
            
            self.db.commit()
            
            # Log deletion
            audit_logger.log_delete(
                "Role",
                str(role_id),
                str(current_user_id),
                f"Role: {role.name}"
            )
            
            # Invalidate cache
            await self.cache.delete(f"{self.CACHE_KEY_PREFIX}{role_id}")
            await self.cache.delete(f"{self.CACHE_KEY_PREFIX}all")
            
            logger.info(f"Role deleted: {role_id}")
        
        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error deleting role: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error deleting role"
            )
