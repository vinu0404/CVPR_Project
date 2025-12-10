"""
Indexer for loading medicines from JSON and populating vector database.
"""

import json
from typing import Dict
from pathlib import Path

from config import settings
from src.utils.logger import get_logger
from .vector_store import get_vector_store

logger = get_logger(__name__)


class MedicineIndexer:
    """Indexer for populating vector database with medicine data."""
    
    def __init__(self):
        """Initialize medicine indexer."""
        self.vector_store = get_vector_store()
        self.medicines_path = settings.medicines_json_path
    
    def load_medicines_from_json(self) -> Dict[str, Dict]:
        """
        Load medicines from JSON file.
        
        Returns:
            Dictionary of medicine data
        """
        try:
            if not self.medicines_path.exists():
                logger.error(f"Medicines JSON file not found: {self.medicines_path}")
                return {}
            
            with open(self.medicines_path, 'r', encoding='utf-8') as f:
                medicines = json.load(f)
            
            logger.info(f"Loaded {len(medicines)} medicines from JSON")
            return medicines
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in medicines file: {e}")
            return {}
        except Exception as e:
            logger.error(f"Error loading medicines JSON: {e}")
            return {}
    
    def index_all_medicines(self) -> bool:
        """
        Load medicines from JSON and index them in vector database.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            logger.info("Starting medicine indexing process")
            
            # Load medicines from JSON
            medicines = self.load_medicines_from_json()
            
            if not medicines:
                logger.warning("No medicines to index")
                return False
            
            # Clear existing collection (optional - comment out to append)
            logger.info("Clearing existing vector store data")
            self.vector_store.clear_collection()
            
            # Add medicines to vector store
            success_count = self.vector_store.add_medicines_batch(medicines)
            
            logger.info(f"Indexing complete: {success_count}/{len(medicines)} medicines indexed")
            
            return success_count > 0
            
        except Exception as e:
            logger.error(f"Error during indexing: {e}")
            return False
    
    def reindex_medicine(self, medicine_name: str) -> bool:
        """
        Reindex a specific medicine.
        
        Args:
            medicine_name: Name of medicine to reindex
            
        Returns:
            True if successful, False otherwise
        """
        try:
            medicines = self.load_medicines_from_json()
            
            if medicine_name not in medicines:
                logger.error(f"Medicine not found in JSON: {medicine_name}")
                return False
            
            # Delete existing entry
            self.vector_store.delete_medicine(medicine_name)
            
            # Add updated entry
            success = self.vector_store.add_medicine(
                medicine_name, 
                medicines[medicine_name]
            )
            
            if success:
                logger.info(f"Successfully reindexed medicine: {medicine_name}")
            
            return success
            
        except Exception as e:
            logger.error(f"Error reindexing medicine {medicine_name}: {e}")
            return False
    
    def get_index_stats(self) -> Dict[str, any]:
        """
        Get statistics about the indexed medicines.
        
        Returns:
            Dictionary with index statistics
        """
        try:
            count = self.vector_store.get_collection_count()
            medicines = self.load_medicines_from_json()
            
            stats = {
                'indexed_count': count,
                'json_count': len(medicines),
                'in_sync': count == len(medicines),
                'collection_name': settings.COLLECTION_NAME,
                'storage_path': str(settings.vector_db_full_path)
            }
            
            return stats
            
        except Exception as e:
            logger.error(f"Error getting index stats: {e}")
            return {}
    
    def validate_index(self) -> bool:
        """
        Validate that all medicines from JSON are indexed.
        
        Returns:
            True if all medicines are indexed, False otherwise
        """
        try:
            medicines = self.load_medicines_from_json()
            indexed_count = self.vector_store.get_collection_count()
            
            if indexed_count != len(medicines):
                logger.warning(
                    f"Index mismatch: {indexed_count} indexed, "
                    f"{len(medicines)} in JSON"
                )
                return False
            
            logger.info("Index validation passed")
            return True
            
        except Exception as e:
            logger.error(f"Error validating index: {e}")
            return False


# Singleton instance
_medicine_indexer = None


def get_medicine_indexer() -> MedicineIndexer:
    """Get or create MedicineIndexer singleton instance."""
    global _medicine_indexer
    if _medicine_indexer is None:
        _medicine_indexer = MedicineIndexer()
    return _medicine_indexer