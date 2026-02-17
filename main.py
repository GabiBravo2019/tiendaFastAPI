"""
Main application entry point.
Initializes FastAPI application with all configurations.
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import time

from app.core.config import get_settings
from app.core.database import create_all_tables
from app.core.logger import logger
from app.cache.redis import cache_service
from app.api.endpoints import auth, roles, users, permissions


settings = get_settings()


# Lifespan context manager for startup and shutdown events
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Handle application startup and shutdown.
    
    Startup:
    - Create database tables
    - Connect to Redis cache
    
    Shutdown:
    - Disconnect from Redis
    """
    # Startup
    logger.info(f"Starting {settings.app_name} v{settings.app_version}")
    logger.info(f"Environment: {settings.environment}")
    
    try:
        # Create database tables
        create_all_tables()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize database: {str(e)}")
        raise
    
    try:
        # Connect to Redis
        await cache_service.connect()
        logger.info("Cache service connected")
    except Exception as e:
        logger.warning(f"Cache service connection failed: {str(e)}")
    
    yield
    
    # Shutdown
    logger.info(f"Shutting down {settings.app_name}")
    await cache_service.disconnect()
    logger.info("Cache service disconnected")


# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    description="Professional API for managing roles and users with RBAC",
    version=settings.app_version,
    lifespan=lifespan
)


# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Middleware for request/response logging
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """
    Middleware to log all HTTP requests and responses.
    
    Logs:
    - Request method and path
    - Response status code
    - Request processing time
    """
    start_time = time.time()
    
    try:
        response = await call_next(request)
        process_time = time.time() - start_time
        
        logger.debug(
            f"{request.method} {request.url.path} - "
            f"Status: {response.status_code} - "
            f"Duration: {process_time:.3f}s"
        )
        
        response.headers["X-Process-Time"] = str(process_time)
        return response
    except Exception as e:
        process_time = time.time() - start_time
        logger.error(
            f"{request.method} {request.url.path} - "
            f"Error: {str(e)} - "
            f"Duration: {process_time:.3f}s"
        )
        raise


# Include routers
app.include_router(auth.router)
app.include_router(roles.router)
app.include_router(users.router)
app.include_router(permissions.router)


# Health check endpoint
@app.get(
    "/health",
    summary="Health Check",
    description="Check if the API is running"
)
async def health_check():
    """
    Health check endpoint.
    
    Returns:
        dict: Status information
    """
    return {
        "status": "healthy",
        "app": settings.app_name,
        "version": settings.app_version
    }


# Root endpoint
@app.get(
    "/",
    summary="API Information",
    description="Get API information and documentation"
)
async def root():
    """
    Root endpoint with API information.
    
    Returns:
        dict: API information
    """
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "environment": settings.environment,
        "docs": "/docs",
        "openapi_schema": "/openapi.json"
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )
