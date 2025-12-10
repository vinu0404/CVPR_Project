"""
AWS Textract service for extracting text from medicine images.
"""

import boto3
from botocore.exceptions import ClientError
from typing import Dict, List, Optional
from pathlib import Path
import io
from PIL import Image

from config import settings
from src.utils.logger import get_logger

logger = get_logger(__name__)


class TextractService:
    """Service for extracting text from images using AWS Textract."""
    
    def __init__(self):
        """Initialize AWS Textract client."""
        try:
            self.client = boto3.client(
                'textract',
                aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
                region_name=settings.AWS_REGION
            )
            logger.info(f"Textract client initialized for region: {settings.AWS_REGION}")
        except Exception as e:
            logger.error(f"Failed to initialize Textract client: {e}")
            raise
    
    def extract_text_from_bytes(self, image_bytes: bytes) -> Dict[str, any]:
        """
        Extract text from image bytes using Textract.
        
        Args:
            image_bytes: Image data as bytes
            
        Returns:
            Dictionary with extracted text and metadata
        """
        try:
            logger.info("Starting text extraction with Textract")
            
            # Call Textract detect_document_text API
            response = self.client.detect_document_text(
                Document={'Bytes': image_bytes}
            )
            
            # Extract text from response
            extracted_text = self._parse_textract_response(response)
            
            logger.info(f"Successfully extracted {len(extracted_text['lines'])} lines of text")
            
            return {
                'success': True,
                'full_text': extracted_text['full_text'],
                'lines': extracted_text['lines'],
                'words': extracted_text['words'],
                'confidence': extracted_text['avg_confidence']
            }
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            logger.error(f"AWS Textract error [{error_code}]: {error_message}")
            
            return {
                'success': False,
                'error': f"Textract error: {error_message}",
                'error_code': error_code
            }
            
        except Exception as e:
            logger.error(f"Unexpected error during text extraction: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def extract_text_from_file(self, file_path: str) -> Dict[str, any]:
        """
        Extract text from image file.
        
        Args:
            file_path: Path to image file
            
        Returns:
            Dictionary with extracted text and metadata
        """
        try:
            # Read image file
            with open(file_path, 'rb') as f:
                image_bytes = f.read()
            
            return self.extract_text_from_bytes(image_bytes)
            
        except FileNotFoundError:
            logger.error(f"Image file not found: {file_path}")
            return {
                'success': False,
                'error': f"File not found: {file_path}"
            }
        except Exception as e:
            logger.error(f"Error reading file {file_path}: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def _parse_textract_response(self, response: Dict) -> Dict[str, any]:
        """
        Parse Textract API response and extract structured data.
        
        Args:
            response: Raw Textract API response
            
        Returns:
            Structured dictionary with text and metadata
        """
        blocks = response.get('Blocks', [])
        
        lines = []
        words = []
        confidences = []
        
        for block in blocks:
            if block['BlockType'] == 'LINE':
                text = block.get('Text', '')
                confidence = block.get('Confidence', 0)
                
                lines.append({
                    'text': text,
                    'confidence': confidence
                })
                confidences.append(confidence)
                
            elif block['BlockType'] == 'WORD':
                text = block.get('Text', '')
                confidence = block.get('Confidence', 0)
                
                words.append({
                    'text': text,
                    'confidence': confidence
                })
        
        # Combine all text
        full_text = '\n'.join([line['text'] for line in lines])
        
        # Calculate average confidence
        avg_confidence = sum(confidences) / len(confidences) if confidences else 0
        
        return {
            'full_text': full_text,
            'lines': lines,
            'words': words,
            'avg_confidence': round(avg_confidence, 2)
        }
    
    def extract_key_value_pairs(self, image_bytes: bytes) -> Dict[str, any]:
        """
        Extract key-value pairs from documents (like medicine labels with structured data).
        
        Args:
            image_bytes: Image data as bytes
            
        Returns:
            Dictionary with key-value pairs
        """
        try:
            logger.info("Starting key-value extraction with Textract")
            
            response = self.client.analyze_document(
                Document={'Bytes': image_bytes},
                FeatureTypes=['FORMS']
            )
            
            key_value_pairs = self._extract_key_values(response)
            
            logger.info(f"Extracted {len(key_value_pairs)} key-value pairs")
            
            return {
                'success': True,
                'key_value_pairs': key_value_pairs
            }
            
        except ClientError as e:
            logger.error(f"AWS Textract key-value extraction error: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def _extract_key_values(self, response: Dict) -> Dict[str, str]:
        """
        Parse key-value pairs from Textract analyze_document response.
        
        Args:
            response: Raw Textract API response
            
        Returns:
            Dictionary of key-value pairs
        """
        blocks = response.get('Blocks', [])
        key_map = {}
        value_map = {}
        block_map = {}
        
        for block in blocks:
            block_id = block['Id']
            block_map[block_id] = block
            
            if block['BlockType'] == 'KEY_VALUE_SET':
                if 'KEY' in block.get('EntityTypes', []):
                    key_map[block_id] = block
                else:
                    value_map[block_id] = block
        
        kvs = {}
        for key_block_id, key_block in key_map.items():
            value_block = self._find_value_block(key_block, value_map)
            key = self._get_text(key_block, block_map)
            value = self._get_text(value_block, block_map) if value_block else ''
            
            if key and value:
                kvs[key] = value
        
        return kvs
    
    def _find_value_block(self, key_block: Dict, value_map: Dict) -> Optional[Dict]:
        """Find corresponding value block for a key block."""
        for relationship in key_block.get('Relationships', []):
            if relationship['Type'] == 'VALUE':
                for value_id in relationship['Ids']:
                    return value_map.get(value_id)
        return None
    
    def _get_text(self, block: Dict, block_map: Dict) -> str:
        """Extract text from a block and its children."""
        text = ''
        if 'Relationships' in block:
            for relationship in block['Relationships']:
                if relationship['Type'] == 'CHILD':
                    for child_id in relationship['Ids']:
                        child_block = block_map.get(child_id)
                        if child_block and child_block['BlockType'] == 'WORD':
                            text += child_block.get('Text', '') + ' '
        return text.strip()


# Singleton instance
_textract_service = None


def get_textract_service() -> TextractService:
    """Get or create TextractService singleton instance."""
    global _textract_service
    if _textract_service is None:
        _textract_service = TextractService()
    return _textract_service