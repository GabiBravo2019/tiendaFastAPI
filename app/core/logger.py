"""
Logging configuration module.
Provides structured logging with file and console handlers.
"""

import logging
import logging.handlers
import os
from datetime import datetime
from pathlib import Path
from app.core.config import get_settings


def setup_logger(name: str = __name__) -> logging.Logger:
    """
    Configure and return a logger instance with both file and console handlers.
    
    Args:
        name: Logger name (typically __name__)
        
    Returns:
        logging.Logger: Configured logger instance
        
    Features:
        - Console output with color formatting
        - File output with rotation
        - Structured logging with timestamps
        - Different log levels for different handlers
    """
    settings = get_settings()
    
    # Create logs directory if it doesn't exist
    log_dir = Path(settings.log_file).parent
    log_dir.mkdir(parents=True, exist_ok=True)
    
    # Create logger
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    
    # Remove existing handlers to avoid duplicates
    logger.handlers.clear()
    
    # Create formatters
    detailed_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    simple_formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Console Handler (INFO level)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(simple_formatter)
    logger.addHandler(console_handler)
    
    # File Handler (DEBUG level with rotation)
    file_handler = logging.handlers.RotatingFileHandler(
        settings.log_file,
        maxBytes=10485760,  # 10MB
        backupCount=10
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(detailed_formatter)
    logger.addHandler(file_handler)
    
    return logger


# Create global logger instance
logger = setup_logger(__name__)


class AuditLogger:
    """
    Specialized logger for audit trail of user actions.
    Logs all create, update, delete operations with user information.
    """
    
    def __init__(self):
        self.audit_logger = setup_logger("audit")
    
    def log_create(self, entity_type: str, entity_id: str, user_id: str, details: str = ""):
        """Log entity creation"""
        message = f"CREATED {entity_type} (ID: {entity_id}) by user {user_id}"
        if details:
            message += f" - {details}"
        self.audit_logger.info(message)
    
    def log_update(self, entity_type: str, entity_id: str, user_id: str, changes: str = ""):
        """Log entity update"""
        message = f"UPDATED {entity_type} (ID: {entity_id}) by user {user_id}"
        if changes:
            message += f" - Changes: {changes}"
        self.audit_logger.info(message)
    
    def log_delete(self, entity_type: str, entity_id: str, user_id: str, reason: str = ""):
        """Log entity deletion"""
        message = f"DELETED {entity_type} (ID: {entity_id}) by user {user_id}"
        if reason:
            message += f" - Reason: {reason}"
        self.audit_logger.warning(message)
    
    def log_access(self, resource: str, user_id: str, action: str):
        """Log resource access"""
        self.audit_logger.info(f"ACCESS {resource} - {action} by user {user_id}")


# Create global audit logger instance
audit_logger = AuditLogger()
