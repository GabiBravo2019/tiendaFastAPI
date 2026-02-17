"""
Audit Log model for tracking all changes in the system.
"""

from sqlalchemy import Column, String, DateTime, Text
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid
from app.core.database import Base


class AuditLog(Base):
    """
    Audit Log model for recording all system changes.
    
    Provides a complete audit trail of who did what and when.
    This is essential for security and compliance.
    
    Attributes:
        id: Unique audit log entry identifier
        user_id: ID of the user performing the action
        action: Type of action (CREATE, UPDATE, DELETE)
        entity_type: Type of entity affected (Role, User, Permission)
        entity_id: ID of the affected entity
        old_values: Previous values (for updates)
        new_values: New values (for updates)
        description: Human-readable description of the change
        ip_address: IP address of the user performing the action
        user_agent: User agent of the user performing the action
        created_at: Timestamp of the action
    """
    
    __tablename__ = "audit_logs"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    action = Column(String(50), nullable=False, index=True)  # CREATE, UPDATE, DELETE
    entity_type = Column(String(50), nullable=False, index=True)  # Role, User, Permission
    entity_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    old_values = Column(Text, nullable=True)
    new_values = Column(Text, nullable=True)
    description = Column(Text, nullable=True)
    ip_address = Column(String(45), nullable=True)  # Supports IPv4 and IPv6
    user_agent = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    def __repr__(self) -> str:
        return f"<AuditLog(id={self.id}, action={self.action}, entity_type={self.entity_type})>"
