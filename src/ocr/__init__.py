"""
OCR module for text extraction from medicine images using AWS Textract.
"""

from .textract_service import TextractService
from .text_preprocessor import TextPreprocessor

__all__ = ['TextractService', 'TextPreprocessor']