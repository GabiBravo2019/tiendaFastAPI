"""
Database connection and session management.
Provides database engines and session factories.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session, declarative_base
from sqlalchemy.pool import NullPool
from app.core.config import get_settings
from app.core.logger import logger
from typing import Generator


settings = get_settings()

# Create engine
engine = create_engine(
    settings.database_url,
    echo=settings.debug,  # Print SQL queries in debug mode
    pool_pre_ping=True,   # Verify connections before using them
    poolclass=NullPool if settings.environment == "testing" else None
)

# Session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Base class for models
Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """
    Get database session for dependency injection in FastAPI.
    
    Yields:
        Session: Database session
        
    Usage in endpoints:
        @router.get("/items")
        def get_items(db: Session = Depends(get_db)):
            return db.query(Item).all()
    """
    db = SessionLocal()
    try:
        yield db
    except Exception as e:
        db.rollback()
        logger.error(f"Database session error: {str(e)}")
        raise
    finally:
        db.close()


def create_all_tables():
    """
    Create all database tables.
    Called during application startup.
    """
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully")
    except Exception as e:
        logger.error(f"Error creating database tables: {str(e)}")
        raise


def drop_all_tables():
    """
    Drop all database tables.
    WARNING: Use only in development or testing!
    """
    try:
        Base.metadata.drop_all(bind=engine)
        logger.warning("All database tables dropped")
    except Exception as e:
        logger.error(f"Error dropping database tables: {str(e)}")
        raise
