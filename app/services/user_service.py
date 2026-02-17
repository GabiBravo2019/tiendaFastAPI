"""
User Service for managing users.
Implements business logic for user operations.
"""

from uuid import UUID
from typing import List, Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from datetime import datetime

from app.models import User, Role
from app.schemas.user import UserCreate, UserUpdate, UserResponse
from app.core.logger import logger, audit_logger
from app.core.security import SecurityService
from app.cache.redis import CacheService


class UserService:
    """
    Service layer for user management.
    Implements CRUD operations with business logic, caching, and audit trail.
    """
    
    CACHE_KEY_PREFIX = "users:"
    CACHE_TTL = 3600  # 1 hour
    
    def __init__(self, db: Session, cache: CacheService):
        """
        Initialize UserService.
        
        Args:
            db: Database session
            cache: Cache service instance
        """
        self.db = db
        self.cache = cache
    
    async def create(
        self,
        user_data: UserCreate,
        current_user_id: UUID
    ) -> UserResponse:
        """
        Create a new user with roles.
        
        Args:
            user_data: User data to create
            current_user_id: ID of user creating the user
            
        Returns:
            UserResponse: Created user
            
        Raises:
            HTTPException: If user already exists or roles not found
        """
        try:
            # Check if email already exists
            existing_email = self.db.query(User).filter(
                User.email == user_data.email
            ).first()
            
            if existing_email:
                logger.warning(
                    f"User creation failed: Email '{user_data.email}' already exists"
                )
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"User with email '{user_data.email}' already exists"
                )
            
            # Check if username already exists
            existing_username = self.db.query(User).filter(
                User.username == user_data.username
            ).first()
            
            if existing_username:
                logger.warning(
                    f"User creation failed: Username '{user_data.username}' already exists"
                )
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"User with username '{user_data.username}' already exists"
                )
            
            # Fetch roles if provided
            roles = []
            if user_data.role_ids:
                roles = self.db.query(Role).filter(
                    Role.id.in_(user_data.role_ids)
                ).all()
                
                if len(roles) != len(user_data.role_ids):
                    logger.warning(f"User creation failed: Some roles not found")
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Some roles not found"
                    )
            
            # Hash password
            password_hash = SecurityService.hash_password(user_data.password)
            
            # Create user
            user = User(
                email=user_data.email,
                username=user_data.username,
                full_name=user_data.full_name,
                password_hash=password_hash,
                created_by_id=current_user_id,
                roles=roles
            )
            
            self.db.add(user)
            self.db.commit()
            self.db.refresh(user)
            
            # Log creation
            audit_logger.log_create(
                "User",
                str(user.id),
                str(current_user_id),
                f"Email: {user.email}, Username: {user.username}, Roles: {len(roles)}"
            )
            
            # Invalidate cache
            await self.cache.delete(f"{self.CACHE_KEY_PREFIX}all")
            
            logger.info(f"User created: {user.id}")
            return UserResponse.from_orm(user)
        
        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error creating user: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error creating user"
            )
    
    async def get_by_id(self, user_id: UUID) -> Optional[UserResponse]:
        """
        Get user by ID with cache.
        
        Args:
            user_id: User ID
            
        Returns:
            UserResponse or None
        """
        cache_key = f"{self.CACHE_KEY_PREFIX}{user_id}"
        
        # Try cache first
        cached = await self.cache.get(cache_key)
        if cached:
            logger.debug(f"User {user_id} retrieved from cache")
            return UserResponse(**cached)
        
        # Query database
        user = self.db.query(User).filter(
            User.id == user_id
        ).first()
        
        if not user:
            return None
        
        # Cache result
        response = UserResponse.from_orm(user)
        await self.cache.set(cache_key, response.model_dump(), self.CACHE_TTL)
        
        return response
    
    async def get_by_email(self, email: str) -> Optional[User]:
        """
        Get user by email (not cached, used for login).
        
        Args:
            email: User email
            
        Returns:
            User or None
        """
        return self.db.query(User).filter(
            User.email == email
        ).first()
    
    async def get_all(self, skip: int = 0, limit: int = 100) -> List[UserResponse]:
        """
        Get all active users.
        
        Args:
            skip: Number of records to skip
            limit: Maximum records to return
            
        Returns:
            List of users
        """
        cache_key = f"{self.CACHE_KEY_PREFIX}all"
        
        # Try cache first
        cached = await self.cache.get(cache_key)
        if cached:
            logger.debug("Users list retrieved from cache")
            return [UserResponse(**u) for u in cached]
        
        # Query database
        users = self.db.query(User).filter(
            User.is_active == True,
            User.deleted_at == None
        ).offset(skip).limit(limit).all()
        
        # Cache result
        responses = [UserResponse.from_orm(u) for u in users]
        await self.cache.set(cache_key, [r.model_dump() for r in responses], self.CACHE_TTL)
        
        return responses
    
    async def update(
        self,
        user_id: UUID,
        user_data: UserUpdate,
        current_user_id: UUID
    ) -> UserResponse:
        """
        Update a user.
        
        Args:
            user_id: User ID to update
            user_data: Updated user data
            current_user_id: ID of user updating the user
            
        Returns:
            UserResponse: Updated user
            
        Raises:
            HTTPException: If user not found
        """
        try:
            user = self.db.query(User).filter(
                User.id == user_id
            ).first()
            
            if not user:
                logger.warning(f"User not found: {user_id}")
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User not found"
                )
            
            # Check if new email is already used by another user
            if user_data.email and user_data.email != user.email:
                existing = self.db.query(User).filter(
                    User.email == user_data.email
                ).first()
                if existing:
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail=f"Email '{user_data.email}' is already in use"
                    )
            
            # Check if new username is already used by another user
            if user_data.username and user_data.username != user.username:
                existing = self.db.query(User).filter(
                    User.username == user_data.username
                ).first()
                if existing:
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail=f"Username '{user_data.username}' is already in use"
                    )
            
            # Update fields
            if user_data.email:
                user.email = user_data.email
            if user_data.username:
                user.username = user_data.username
            if user_data.full_name:
                user.full_name = user_data.full_name
            if user_data.password:
                user.password_hash = SecurityService.hash_password(user_data.password)
            if user_data.is_active is not None:
                user.is_active = user_data.is_active
            
            # Update roles if provided
            if user_data.role_ids is not None:
                roles = self.db.query(Role).filter(
                    Role.id.in_(user_data.role_ids)
                ).all()
                
                if len(roles) != len(user_data.role_ids):
                    logger.warning(f"User update failed: Some roles not found")
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Some roles not found"
                    )
                
                user.roles = roles
            
            user.updated_by_id = current_user_id
            user.updated_at = datetime.utcnow()
            
            self.db.commit()
            self.db.refresh(user)
            
            # Log update
            audit_logger.log_update(
                "User",
                str(user_id),
                str(current_user_id),
                f"Changes: {user_data.model_dump(exclude_none=True)}"
            )
            
            # Invalidate cache
            await self.cache.delete(f"{self.CACHE_KEY_PREFIX}{user_id}")
            await self.cache.delete(f"{self.CACHE_KEY_PREFIX}all")
            
            logger.info(f"User updated: {user_id}")
            return UserResponse.from_orm(user)
        
        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error updating user: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error updating user"
            )
    
    async def delete(
        self,
        user_id: UUID,
        current_user_id: UUID
    ) -> None:
        """
        Soft delete a user (mark as deleted, don't remove from DB for audit trail).
        
        Args:
            user_id: User ID to delete
            current_user_id: ID of user deleting the user
            
        Raises:
            HTTPException: If user not found
        """
        try:
            user = self.db.query(User).filter(
                User.id == user_id
            ).first()
            
            if not user:
                logger.warning(f"User not found: {user_id}")
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User not found"
                )
            
            # Soft delete
            user.deleted_by_id = current_user_id
            user.deleted_at = datetime.utcnow()
            user.is_active = False
            
            self.db.commit()
            
            # Log deletion
            audit_logger.log_delete(
                "User",
                str(user_id),
                str(current_user_id),
                f"User: {user.email}"
            )
            
            # Invalidate cache
            await self.cache.delete(f"{self.CACHE_KEY_PREFIX}{user_id}")
            await self.cache.delete(f"{self.CACHE_KEY_PREFIX}all")
            
            logger.info(f"User deleted: {user_id}")
        
        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error deleting user: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error deleting user"
            )
