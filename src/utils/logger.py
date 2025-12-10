"""
Logging configuration using loguru.
"""

import sys
from loguru import logger
from pathlib import Path
from config import settings


def setup_logger():
    """Configure loguru logger with file and console output."""
    
    # Remove default logger
    logger.remove()
    
    # Create logs directory
    logs_dir = settings.project_root / "logs"
    logs_dir.mkdir(exist_ok=True)
    
    # Console handler with color
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level=settings.LOG_LEVEL,
        colorize=True
    )
    
    # File handler for all logs
    logger.add(
        logs_dir / "app_{time:YYYY-MM-DD}.log",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        level="DEBUG",
        rotation="00:00",  # Rotate at midnight
        retention="7 days",  # Keep logs for 7 days
        compression="zip"
    )
    
    # File handler for errors only
    logger.add(
        logs_dir / "errors_{time:YYYY-MM-DD}.log",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        level="ERROR",
        rotation="00:00",
        retention="30 days",
        compression="zip"
    )
    
    logger.info(f"Logger initialized with level: {settings.LOG_LEVEL}")


# Setup logger on import
setup_logger()


def get_logger(name: str):
    """
    Get a logger instance for a specific module.
    
    Args:
        name: Module name (usually __name__)
        
    Returns:
        Logger instance
    """
    return logger.bind(name=name)