"""
Validation utilities for input data.
"""

from typing import Tuple, Optional
from pathlib import Path
import re

from config import settings
from .logger import get_logger

logger = get_logger(__name__)


def validate_image_size(file_size: int) -> Tuple[bool, Optional[str]]:
    """
    Validate image file size.
    
    Args:
        file_size: Size in bytes
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    max_size = settings.max_image_size_bytes
    
    if file_size > max_size:
        size_mb = file_size / (1024 * 1024)
        max_mb = max_size / (1024 * 1024)
        error = f"File size ({size_mb:.1f}MB) exceeds maximum ({max_mb:.0f}MB)"
        logger.warning(error)
        return False, error
    
    if file_size == 0:
        error = "File is empty"
        logger.warning(error)
        return False, error
    
    return True, None


def validate_image_format(filename: str) -> Tuple[bool, Optional[str]]:
    """
    Validate image file format by extension.
    
    Args:
        filename: Name of the file
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    allowed_formats = settings.allowed_formats_list
    
    # Extract extension
    extension = Path(filename).suffix.lower().lstrip('.')
    
    if not extension:
        error = "File has no extension"
        logger.warning(error)
        return False, error
    
    if extension not in allowed_formats:
        error = f"Format '.{extension}' not allowed. Allowed: {', '.join(allowed_formats)}"
        logger.warning(error)
        return False, error
    
    return True, None


def validate_image(filename: str, file_size: int) -> Tuple[bool, Optional[str]]:
    """
    Validate both image format and size.
    
    Args:
        filename: Name of the file
        file_size: Size in bytes
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    # Validate format
    format_valid, format_error = validate_image_format(filename)
    if not format_valid:
        return False, format_error
    
    # Validate size
    size_valid, size_error = validate_image_size(file_size)
    if not size_valid:
        return False, size_error
    
    logger.debug(f"Image validation passed for: {filename}")
    return True, None


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename to remove potentially dangerous characters.
    
    Args:
        filename: Original filename
        
    Returns:
        Sanitized filename
    """
    # Remove path components
    filename = Path(filename).name
    
    # Replace spaces with underscores
    filename = filename.replace(' ', '_')
    
    # Remove special characters except dot, dash, underscore
    filename = re.sub(r'[^a-zA-Z0-9._-]', '', filename)
    
    # Ensure it's not empty
    if not filename:
        filename = "unnamed_file"
    
    logger.debug(f"Sanitized filename: {filename}")
    return filename


def validate_medicine_name(name: str) -> Tuple[bool, Optional[str]]:
    """
    Validate medicine name format.
    
    Args:
        name: Medicine name
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not name or not name.strip():
        return False, "Medicine name cannot be empty"
    
    if len(name) < 2:
        return False, "Medicine name too short"
    
    if len(name) > 100:
        return False, "Medicine name too long"
    
    # Check for valid characters (letters, numbers, spaces, hyphens)
    if not re.match(r'^[a-zA-Z0-9\s\-]+$', name):
        return False, "Medicine name contains invalid characters"
    
    return True, None


def validate_text_length(text: str, min_length: int = 5, max_length: int = 10000) -> Tuple[bool, Optional[str]]:
    """
    Validate text length.
    
    Args:
        text: Text to validate
        min_length: Minimum required length
        max_length: Maximum allowed length
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not text or not text.strip():
        return False, "Text is empty"
    
    text_length = len(text.strip())
    
    if text_length < min_length:
        return False, f"Text too short (minimum {min_length} characters)"
    
    if text_length > max_length:
        return False, f"Text too long (maximum {max_length} characters)"
    
    return True, None


def validate_extracted_text(text: str) -> Tuple[bool, Optional[str]]:
    """
    Validate extracted OCR text.
    
    Args:
        text: Extracted text
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    # Check if text exists and has minimum length
    is_valid, error = validate_text_length(text, min_length=3, max_length=5000)
    
    if not is_valid:
        logger.warning(f"Extracted text validation failed: {error}")
        return False, "Extracted text is too short or empty. Please provide a clearer image."
    
    # Check if text has some alphanumeric characters
    alphanumeric_count = sum(c.isalnum() for c in text)
    if alphanumeric_count < 3:
        return False, "Extracted text doesn't contain enough readable characters"
    
    return True, None