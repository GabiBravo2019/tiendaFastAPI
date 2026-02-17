"""
Authentication Service for handling user authentication.
Manages login, token generation, and token refresh.
"""

from uuid import UUID
from datetime import datetime, timedelta
from fastapi import HTTPException, status

from app.schemas.auth import TokenResponse, LoginRequest
from app.core.security import SecurityService
from app.core.logger import logger
from app.services.user_service import UserService
from app.cache.redis import CacheService
from sqlalchemy.orm import Session


class AuthService:
    """
    Service layer for authentication.
    Handles user login, token generation, and token refresh.
    """
    
    def __init__(self, db: Session, cache: CacheService, user_service: UserService):
        """
        Initialize AuthService.
        
        Args:
            db: Database session
            cache: Cache service instance
            user_service: User service instance
        """
        self.db = db
        self.cache = cache
        self.user_service = user_service
    
    async def login(self, login_data: LoginRequest) -> TokenResponse:
        """
        Authenticate user and return tokens.
        
        Args:
            login_data: Login credentials (email and password)
            
        Returns:
            TokenResponse: Access token, refresh token, and user info
            
        Raises:
            HTTPException: If credentials are invalid
        """
        try:
            # Find user by email
            user = await self.user_service.get_by_email(login_data.email)
            
            if not user:
                logger.warning(f"Login failed: User with email '{login_data.email}' not found")
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid email or password"
                )
            
            # Verify password
            if not SecurityService.verify_password(login_data.password, user.password_hash):
                logger.warning(f"Login failed: Invalid password for user '{login_data.email}'")
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid email or password"
                )
            
            # Check if user is active
            if not user.is_active:
                logger.warning(f"Login failed: User '{login_data.email}' is not active")
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="User account is disabled"
                )
            
            # Generate tokens
            access_token = SecurityService.create_access_token(
                data={"sub": str(user.id), "email": user.email}
            )
            refresh_token = SecurityService.create_refresh_token(
                data={"sub": str(user.id), "email": user.email}
            )
            
            # Update last login
            user.last_login = datetime.utcnow()
            self.db.commit()
            
            # Log successful login
            logger.info(f"User logged in successfully: {user.email}")
            
            return TokenResponse(
                access_token=access_token,
                refresh_token=refresh_token,
                user_id=user.id
            )
        
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error during login: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error during authentication"
            )
    
    async def refresh_token(self, refresh_token: str) -> TokenResponse:
        """
        Generate new access token from refresh token.
        
        Args:
            refresh_token: Valid refresh token
            
        Returns:
            TokenResponse: New access token and refresh token
            
        Raises:
            HTTPException: If token is invalid or expired
        """
        try:
            # Verify refresh token
            payload = SecurityService.verify_token(refresh_token)
            
            # Check token type
            if payload.get("type") != "refresh":
                logger.warning("Invalid token type in refresh request")
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid token type"
                )
            
            user_id = payload.get("sub")
            email = payload.get("email")
            
            if not user_id or not email:
                logger.warning("Invalid token payload in refresh request")
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid token"
                )
            
            # Generate new tokens
            access_token = SecurityService.create_access_token(
                data={"sub": user_id, "email": email}
            )
            new_refresh_token = SecurityService.create_refresh_token(
                data={"sub": user_id, "email": email}
            )
            
            logger.info(f"Token refreshed for user: {user_id}")
            
            return TokenResponse(
                access_token=access_token,
                refresh_token=new_refresh_token,
                user_id=UUID(user_id)
            )
        
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error refreshing token: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token"
            )
