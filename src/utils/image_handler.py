"""
Image handling utilities for validation and preprocessing.
"""

from PIL import Image
import io
from typing import Tuple, Optional
from pathlib import Path

from config import settings
from .logger import get_logger

logger = get_logger(__name__)


class ImageHandler:
    """Handler for image validation and preprocessing."""
    
    def __init__(self):
        """Initialize image handler."""
        self.max_size_bytes = settings.max_image_size_bytes
        self.allowed_formats = settings.allowed_formats_list
        logger.info("Image handler initialized")
    
    def validate_image(self, image_bytes: bytes) -> Tuple[bool, Optional[str]]:
        """
        Validate image data.
        
        Args:
            image_bytes: Image data as bytes
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            # Check size
            if len(image_bytes) > self.max_size_bytes:
                size_mb = len(image_bytes) / (1024 * 1024)
                error = f"Image size ({size_mb:.1f}MB) exceeds maximum allowed size ({settings.MAX_IMAGE_SIZE_MB}MB)"
                logger.warning(error)
                return False, error
            
            # Try to open image
            image = Image.open(io.BytesIO(image_bytes))
            
            # Check format
            if image.format.lower() not in self.allowed_formats:
                error = f"Image format '{image.format}' not allowed. Allowed formats: {', '.join(self.allowed_formats)}"
                logger.warning(error)
                return False, error
            
            # Check if image can be read
            image.verify()
            
            logger.info(f"Image validation passed: {image.format}, {image.size}")
            return True, None
            
        except Exception as e:
            error = f"Invalid image: {str(e)}"
            logger.error(error)
            return False, error
    
    def get_image_info(self, image_bytes: bytes) -> Optional[dict]:
        """
        Get information about an image.
        
        Args:
            image_bytes: Image data as bytes
            
        Returns:
            Dictionary with image information or None
        """
        try:
            image = Image.open(io.BytesIO(image_bytes))
            
            info = {
                'format': image.format,
                'mode': image.mode,
                'size': image.size,
                'width': image.width,
                'height': image.height,
                'file_size_bytes': len(image_bytes),
                'file_size_mb': round(len(image_bytes) / (1024 * 1024), 2)
            }
            
            logger.debug(f"Image info: {info}")
            return info
            
        except Exception as e:
            logger.error(f"Error getting image info: {e}")
            return None
    
    def resize_if_needed(
        self, 
        image_bytes: bytes, 
        max_dimension: int = 2048
    ) -> bytes:
        """
        Resize image if it's too large.
        
        Args:
            image_bytes: Original image bytes
            max_dimension: Maximum width or height
            
        Returns:
            Resized image bytes (or original if no resize needed)
        """
        try:
            image = Image.open(io.BytesIO(image_bytes))
            
            # Check if resize needed
            if image.width <= max_dimension and image.height <= max_dimension:
                logger.debug("No resize needed")
                return image_bytes
            
            # Calculate new size maintaining aspect ratio
            if image.width > image.height:
                new_width = max_dimension
                new_height = int((max_dimension / image.width) * image.height)
            else:
                new_height = max_dimension
                new_width = int((max_dimension / image.height) * image.width)
            
            # Resize
            resized_image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
            
            # Save to bytes
            output = io.BytesIO()
            resized_image.save(output, format=image.format)
            resized_bytes = output.getvalue()
            
            logger.info(f"Image resized from {image.size} to {resized_image.size}")
            return resized_bytes
            
        except Exception as e:
            logger.error(f"Error resizing image: {e}")
            return image_bytes  # Return original on error
    
    def convert_to_rgb(self, image_bytes: bytes) -> bytes:
        """
        Convert image to RGB mode if needed.
        
        Args:
            image_bytes: Original image bytes
            
        Returns:
            Converted image bytes
        """
        try:
            image = Image.open(io.BytesIO(image_bytes))
            
            if image.mode != 'RGB':
                logger.info(f"Converting image from {image.mode} to RGB")
                rgb_image = image.convert('RGB')
                
                output = io.BytesIO()
                rgb_image.save(output, format='JPEG')
                return output.getvalue()
            
            return image_bytes
            
        except Exception as e:
            logger.error(f"Error converting to RGB: {e}")
            return image_bytes
    
    def preprocess_image(self, image_bytes: bytes) -> Tuple[bytes, dict]:
        """
        Preprocess image for OCR.
        
        Args:
            image_bytes: Original image bytes
            
        Returns:
            Tuple of (processed_bytes, processing_info)
        """
        processing_info = {
            'original_size': len(image_bytes),
            'resized': False,
            'converted_to_rgb': False
        }
        
        try:
            # Get original info
            original_info = self.get_image_info(image_bytes)
            if original_info:
                processing_info['original_format'] = original_info['format']
                processing_info['original_dimensions'] = original_info['size']
            
            # Resize if needed
            processed_bytes = self.resize_if_needed(image_bytes, max_dimension=2048)
            if len(processed_bytes) != len(image_bytes):
                processing_info['resized'] = True
            
            # Convert to RGB if needed
            image = Image.open(io.BytesIO(processed_bytes))
            if image.mode != 'RGB':
                processed_bytes = self.convert_to_rgb(processed_bytes)
                processing_info['converted_to_rgb'] = True
            
            processing_info['final_size'] = len(processed_bytes)
            
            logger.info(f"Image preprocessing complete: {processing_info}")
            return processed_bytes, processing_info
            
        except Exception as e:
            logger.error(f"Error preprocessing image: {e}")
            return image_bytes, processing_info
    
    def save_image(self, image_bytes: bytes, filename: str, directory: Path = None) -> bool:
        """
        Save image to disk.
        
        Args:
            image_bytes: Image data
            filename: Filename to save as
            directory: Directory to save in (default: data/sample_images)
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if directory is None:
                directory = settings.data_dir / "sample_images"
            
            directory.mkdir(parents=True, exist_ok=True)
            filepath = directory / filename
            
            with open(filepath, 'wb') as f:
                f.write(image_bytes)
            
            logger.info(f"Image saved to: {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Error saving image: {e}")
            return False


# Singleton instance
_image_handler = None


def get_image_handler() -> ImageHandler:
    """Get or create ImageHandler singleton instance."""
    global _image_handler
    if _image_handler is None:
        _image_handler = ImageHandler()
    return _image_handler