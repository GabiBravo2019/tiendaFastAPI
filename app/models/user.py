"""
User model for user management system.
"""

from sqlalchemy import Column, String, DateTime, Boolean, ForeignKey, Table
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid
from app.core.database import Base


# Association table for many-to-many relationship between users and roles
user_roles = Table(
    'user_roles',
    Base.metadata,
    Column('user_id', UUID(as_uuid=True), ForeignKey('users.id', ondelete='CASCADE'), primary_key=True),
    Column('role_id', UUID(as_uuid=True), ForeignKey('roles.id', ondelete='CASCADE'), primary_key=True)
)


class User(Base):
    """
    User model for managing users in the system.
    
    Users can have one or more roles, each role has multiple permissions.
    This supports role-based access control (RBAC).
    
    Attributes:
        id: Unique user identifier
        email: User email (unique)
        username: Username (unique)
        full_name: User's full name
        password_hash: Hashed password (never store plain text)
        roles: List of roles assigned to this user
        is_active: Whether user is active
        last_login: Last login timestamp
        created_by_id: ID of user who created this user
        created_at: Creation timestamp
        updated_by_id: ID of user who last updated this user
        updated_at: Last update timestamp
        deleted_by_id: ID of user who deleted this user (if applicable)
        deleted_at: Deletion timestamp (if applicable)
    """
    
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    full_name = Column(String(255), nullable=False)
    password_hash = Column(String(255), nullable=False)
    
    # Roles relationship
    roles = relationship(
        "Role",
        secondary=user_roles,
        lazy="selectin"  # Eager loading
    )
    
    is_active = Column(Boolean, default=True, index=True)
    last_login = Column(DateTime, nullable=True)
    
    # Audit fields
    created_by_id = Column(UUID(as_uuid=True), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    updated_by_id = Column(UUID(as_uuid=True), nullable=True)
    updated_at = Column(DateTime, nullable=True, onupdate=datetime.utcnow)
    
    deleted_by_id = Column(UUID(as_uuid=True), nullable=True)
    deleted_at = Column(DateTime, nullable=True)
    
    def __repr__(self) -> str:
        return f"<User(id={self.id}, email={self.email}, username={self.username})>"
