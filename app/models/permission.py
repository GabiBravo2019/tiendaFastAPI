"""
Permission model for role-based access control.
"""

from sqlalchemy import Column, String, Text, DateTime, Boolean
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid
from app.core.database import Base


class Permission(Base):
    """
    Permission model representing granular permissions in the system.
    
    Permissions are assigned to roles to control access.
    This follows the principle of least privilege.
    
    Attributes:
        id: Unique permission identifier
        name: Permission name (e.g., 'create_user', 'edit_role')
        code: Unique permission code for easy reference
        description: Human-readable permission description
        is_active: Whether permission is active
        created_at: Creation timestamp
    """
    
    __tablename__ = "permissions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), unique=True, nullable=False, index=True)
    code = Column(String(100), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    def __repr__(self) -> str:
        return f"<Permission(id={self.id}, name={self.name}, code={self.code})>"
