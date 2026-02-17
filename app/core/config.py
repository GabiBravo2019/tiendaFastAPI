"""
Configuration module for the FastAPI application.
Loads environment variables and provides centralized configuration.
"""

from pydantic_settings import BaseSettings
from typing import Optional, List
from functools import lru_cache


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    
    This class follows the principle of dependency injection,
    allowing for easy testing and configuration management.
    """
    
    # Database Settings
    database_url: str
    
    # JWT Settings
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7
    
    # Redis Settings
    redis_url: str = "redis://localhost:6379/0"
    
    # Application Settings
    app_name: str = "PythonFastAPI API"
    app_version: str = "1.0.0"
    debug: bool = False
    environment: str = "production"
    
    # Logging Settings
    log_level: str = "INFO"
    log_file: str = "logs/app.log"
    
    # CORS Settings
    allowed_origins: List[str] = ["http://localhost:3000", "http://localhost:8000"]
    
    # Email Settings
    smtp_server: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_user: str
    smtp_password: str
    smtp_from: str
    
    class Config:
        env_file = ".env"
        case_sensitive = False
        from_attributes = True


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached settings instance.
    
    Returns:
        Settings: Application settings
        
    Note:
        Uses LRU cache to avoid reloading environment variables.
        This is useful for dependency injection in FastAPI.
    """
    return Settings()
