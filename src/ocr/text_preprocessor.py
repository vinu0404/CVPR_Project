"""
Text preprocessing utilities for cleaning and normalizing extracted text.
"""

import re
from typing import List, Dict
from src.utils.logger import get_logger

logger = get_logger(__name__)


class TextPreprocessor:
    """Preprocessor for cleaning and normalizing OCR extracted text."""
    
    def __init__(self):
        """Initialize text preprocessor."""
        # Common medicine-related terms to preserve
        self.preserve_terms = [
            'mg', 'ml', 'mcg', 'iu', 'tablet', 'capsule', 'syrup',
            'injection', 'cream', 'ointment', 'drops', 'suspension'
        ]
    
    def clean_text(self, text: str) -> str:
        """
        Clean and normalize extracted text.
        
        Args:
            text: Raw extracted text
            
        Returns:
            Cleaned text
        """
        if not text:
            return ""
        
        logger.debug(f"Cleaning text of length: {len(text)}")
        
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        # Remove special characters but keep important punctuation
        text = re.sub(r'[^\w\s\.\,\-\(\)\%\/]', ' ', text)
        
        # Normalize multiple spaces
        text = re.sub(r'\s+', ' ', text)
        
        # Remove leading/trailing whitespace
        text = text.strip()
        
        logger.debug(f"Cleaned text length: {len(text)}")
        
        return text
    
    def extract_medicine_name(self, text: str) -> List[str]:
        """
        Extract potential medicine names from text.
        Medicine names are usually capitalized or all caps.
        
        Args:
            text: Cleaned text
            
        Returns:
            List of potential medicine names
        """
        lines = text.split('\n')
        potential_names = []
        
        for line in lines[:5]:  # Check first 5 lines
            line = line.strip()
            
            # Look for capitalized words or all caps
            if line and (line[0].isupper() or line.isupper()):
                # Remove common prefixes
                line = re.sub(r'^(TAB|CAP|SYR|INJ|TABLET|CAPSULE)\s+', '', line, flags=re.IGNORECASE)
                
                # Extract main word(s)
                words = line.split()
                if words:
                    potential_names.append(words[0].lower())
        
        logger.debug(f"Extracted potential medicine names: {potential_names}")
        
        return potential_names
    
    def extract_dosage_info(self, text: str) -> Dict[str, str]:
        """
        Extract dosage information from text.
        
        Args:
            text: Cleaned text
            
        Returns:
            Dictionary with dosage information
        """
        dosage_info = {}
        
        # Pattern for dosage like "500mg", "10ml", "250mcg"
        dosage_pattern = r'(\d+\.?\d*)\s*(mg|ml|mcg|iu|g|l)'
        matches = re.findall(dosage_pattern, text, re.IGNORECASE)
        
        if matches:
            dosage_info['strength'] = f"{matches[0][0]}{matches[0][1]}"
        
        # Pattern for quantity like "10 tablets", "30 capsules"
        quantity_pattern = r'(\d+)\s*(tablet|capsule|pill)s?'
        quantity_match = re.search(quantity_pattern, text, re.IGNORECASE)
        
        if quantity_match:
            dosage_info['quantity'] = f"{quantity_match.group(1)} {quantity_match.group(2)}s"
        
        logger.debug(f"Extracted dosage info: {dosage_info}")
        
        return dosage_info
    
    def extract_manufacturer(self, text: str) -> str:
        """
        Extract manufacturer information from text.
        
        Args:
            text: Cleaned text
            
        Returns:
            Manufacturer name if found
        """
        # Common patterns for manufacturer
        patterns = [
            r'(?:manufactured by|mfg by|made by)[:\s]+([^\n]+)',
            r'(?:pharma|pharmaceuticals|labs|laboratory)[:\s]+([^\n]+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                manufacturer = match.group(1).strip()
                logger.debug(f"Found manufacturer: {manufacturer}")
                return manufacturer
        
        return ""
    
    def extract_expiry_date(self, text: str) -> str:
        """
        Extract expiry date from text.
        
        Args:
            text: Cleaned text
            
        Returns:
            Expiry date if found
        """
        # Patterns for expiry date
        patterns = [
            r'(?:exp|expiry|expires)[:\s]+(\d{2}[/-]\d{2}[/-]\d{2,4})',
            r'(?:exp|expiry|expires)[:\s]+([A-Za-z]+\s+\d{4})',
            r'(\d{2}[/-]\d{2}[/-]\d{2,4})'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                expiry = match.group(1).strip()
                logger.debug(f"Found expiry date: {expiry}")
                return expiry
        
        return ""
    
    def preprocess_for_search(self, text: str) -> str:
        """
        Preprocess text specifically for vector search.
        
        Args:
            text: Raw text
            
        Returns:
            Text optimized for vector search
        """
        # Clean text
        cleaned = self.clean_text(text)
        
        # Convert to lowercase for better matching
        cleaned = cleaned.lower()
        
        # Remove very short words (less than 2 chars) except preserved terms
        words = cleaned.split()
        filtered_words = [
            word for word in words 
            if len(word) >= 2 or word in self.preserve_terms
        ]
        
        result = ' '.join(filtered_words)
        
        logger.debug(f"Preprocessed text for search: {result[:100]}...")
        
        return result
    
    def extract_key_information(self, text: str) -> Dict[str, any]:
        """
        Extract all key information from text in one pass.
        
        Args:
            text: Raw extracted text
            
        Returns:
            Dictionary with all extracted information
        """
        cleaned_text = self.clean_text(text)
        
        info = {
            'cleaned_text': cleaned_text,
            'potential_names': self.extract_medicine_name(text),
            'dosage_info': self.extract_dosage_info(cleaned_text),
            'manufacturer': self.extract_manufacturer(cleaned_text),
            'expiry_date': self.extract_expiry_date(cleaned_text),
            'search_text': self.preprocess_for_search(text)
        }
        
        logger.info(f"Extracted key information: {list(info.items())}")
        
        return info


# Singleton instance
_text_preprocessor = None


def get_text_preprocessor() -> TextPreprocessor:
    """Get or create TextPreprocessor singleton instance."""
    global _text_preprocessor
    if _text_preprocessor is None:
        _text_preprocessor = TextPreprocessor()
    return _text_preprocessor