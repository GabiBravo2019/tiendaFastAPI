"""
Role model for role-based access control system.
"""

from sqlalchemy import Column, String, Text, DateTime, Boolean, ForeignKey, Table
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid
from app.core.database import Base


# Association table for many-to-many relationship between roles and permissions
role_permissions = Table(
    'role_permissions',
    Base.metadata,
    Column('role_id', UUID(as_uuid=True), ForeignKey('roles.id', ondelete='CASCADE'), primary_key=True),
    Column('permission_id', UUID(as_uuid=True), ForeignKey('permissions.id', ondelete='CASCADE'), primary_key=True)
)


class Role(Base):
    """
    Role model for managing roles in the system.
    
    Roles are collections of permissions that can be assigned to users.
    This follows the RBAC (Role-Based Access Control) pattern.
    
    Attributes:
        id: Unique role identifier
        name: Role name (e.g., 'admin', 'user', 'editor')
        description: Role description
        permissions: List of permissions assigned to this role
        is_active: Whether role is active
        created_by_id: ID of user who created the role
        created_at: Creation timestamp
        updated_by_id: ID of user who last updated the role
        updated_at: Last update timestamp
        deleted_by_id: ID of user who deleted the role (if applicable)
        deleted_at: Deletion timestamp (if applicable)
    """
    
    __tablename__ = "roles"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)
    
    # Permissions relationship
    permissions = relationship(
        "Permission",
        secondary=role_permissions,
        lazy="selectin",  # Eager loading
        cascade="all, delete"
    )
    
    is_active = Column(Boolean, default=True, index=True)
    
    # Audit fields
    created_by_id = Column(UUID(as_uuid=True), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    updated_by_id = Column(UUID(as_uuid=True), nullable=True)
    updated_at = Column(DateTime, nullable=True, onupdate=datetime.utcnow)
    
    deleted_by_id = Column(UUID(as_uuid=True), nullable=True)
    deleted_at = Column(DateTime, nullable=True)
    
    def __repr__(self) -> str:
        return f"<Role(id={self.id}, name={self.name})>"
