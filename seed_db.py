"""
Database seeding script.
Creates initial permissions, roles, and test users.
Run this script to initialize the database with sample data.
"""

from uuid import uuid4
from app.core.database import SessionLocal, create_all_tables
from app.core.security import SecurityService
from app.core.logger import logger
from app.models import User, Role, Permission
from datetime import datetime


def seed_database():
    """
    Seed the database with initial data.
    """
    try:
        # Create tables
        create_all_tables()
        logger.info("Database tables created")
        
        db = SessionLocal()
        
        # Create system user ID for seed operations
        system_user_id = uuid4()
        
        # Create permissions
        permissions_data = [
            {
                "name": "Create User",
                "code": "create_user",
                "description": "Permission to create new users"
            },
            {
                "name": "Edit User",
                "code": "edit_user",
                "description": "Permission to edit user information"
            },
            {
                "name": "Delete User",
                "code": "delete_user",
                "description": "Permission to delete users"
            },
            {
                "name": "View User",
                "code": "view_user",
                "description": "Permission to view user information"
            },
            {
                "name": "Create Role",
                "code": "create_role",
                "description": "Permission to create new roles"
            },
            {
                "name": "Edit Role",
                "code": "edit_role",
                "description": "Permission to edit roles"
            },
            {
                "name": "Delete Role",
                "code": "delete_role",
                "description": "Permission to delete roles"
            },
            {
                "name": "View Role",
                "code": "view_role",
                "description": "Permission to view roles"
            },
            {
                "name": "Create Permission",
                "code": "create_permission",
                "description": "Permission to create new permissions"
            },
            {
                "name": "Edit Permission",
                "code": "edit_permission",
                "description": "Permission to edit permissions"
            },
            {
                "name": "Delete Permission",
                "code": "delete_permission",
                "description": "Permission to delete permissions"
            },
            {
                "name": "View Permission",
                "code": "view_permission",
                "description": "Permission to view permissions"
            },
        ]
        
        permissions = []
        for perm_data in permissions_data:
            permission = Permission(
                name=perm_data["name"],
                code=perm_data["code"],
                description=perm_data["description"]
            )
            db.add(permission)
            permissions.append(permission)
        
        db.commit()
        logger.info(f"Created {len(permissions)} permissions")
        
        # Create roles
        admin_role = Role(
            name="Admin",
            description="Administrator with full permissions",
            created_by_id=system_user_id,
            permissions=permissions
        )
        
        user_role = Role(
            name="User",
            description="Regular user with basic permissions",
            created_by_id=system_user_id,
            permissions=[p for p in permissions if p.code.startswith("view_")]
        )
        
        db.add(admin_role)
        db.add(user_role)
        db.commit()
        
        logger.info("Created 2 roles: Admin and User")
        
        # Create test users
        admin_user = User(
            email="admin@example.com",
            username="admin",
            full_name="Administrator User",
            password_hash=SecurityService.hash_password("admin123456"),
            created_by_id=system_user_id,
            roles=[admin_role]
        )
        
        test_user = User(
            email="user@example.com",
            username="testuser",
            full_name="Test User",
            password_hash=SecurityService.hash_password("user123456"),
            created_by_id=system_user_id,
            roles=[user_role]
        )
        
        db.add(admin_user)
        db.add(test_user)
        db.commit()
        
        logger.info("Created 2 test users:")
        logger.info("  - admin@example.com / admin123456 (Admin role)")
        logger.info("  - user@example.com / user123456 (User role)")
        
        logger.info("Database seeding completed successfully!")
        
        db.close()
    
    except Exception as e:
        logger.error(f"Error seeding database: {str(e)}")
        raise


if __name__ == "__main__":
    seed_database()
