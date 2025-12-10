"""
Vector store implementation using ChromaDB for medicine information retrieval.
"""

import chromadb
from chromadb.config import Settings as ChromaSettings
from typing import List, Dict, Optional
import json

from config import settings
from src.utils.logger import get_logger
from .embeddings import get_embedding_service

logger = get_logger(__name__)


class VectorStore:
    """Vector store for medicine embeddings using ChromaDB."""
    
    def __init__(self):
        """Initialize ChromaDB vector store."""
        try:
            # Create ChromaDB client with persistent storage
            self.client = chromadb.Client(ChromaSettings(
                persist_directory=str(settings.vector_db_full_path),
                anonymized_telemetry=False
            ))
            
            self.collection_name = settings.COLLECTION_NAME
            self.embedding_service = get_embedding_service()
            
            # Get or create collection
            self.collection = self._get_or_create_collection()
            
            logger.info(f"Vector store initialized with collection: {self.collection_name}")
            
        except Exception as e:
            logger.error(f"Failed to initialize vector store: {e}")
            raise
    
    def _get_or_create_collection(self):
        """Get existing collection or create new one."""
        try:
            # Try to get existing collection
            collection = self.client.get_collection(name=self.collection_name)
            logger.info(f"Loaded existing collection: {self.collection_name}")
            return collection
        except:
            # Create new collection if doesn't exist
            collection = self.client.create_collection(
                name=self.collection_name,
                metadata={"description": "Medicine information embeddings"}
            )
            logger.info(f"Created new collection: {self.collection_name}")
            return collection
    
    def add_medicine(self, medicine_name: str, medicine_data: Dict) -> bool:
        """
        Add a medicine to the vector store.
        
        Args:
            medicine_name: Name of the medicine
            medicine_data: Dictionary with medicine information
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Create document text from medicine data
            doc_text = self._create_document_text(medicine_name, medicine_data)
            
            # Generate embedding
            embedding = self.embedding_service.generate_embedding(doc_text)
            
            if not embedding:
                logger.error(f"Failed to generate embedding for {medicine_name}")
                return False
            
            # Add to collection
            self.collection.add(
                embeddings=[embedding],
                documents=[doc_text],
                metadatas=[{
                    "medicine_name": medicine_name,
                    "generic_name": medicine_data.get("generic_name", ""),
                    "category": medicine_data.get("category", ""),
                    "data": json.dumps(medicine_data)
                }],
                ids=[medicine_name.lower().replace(" ", "_")]
            )
            
            logger.info(f"Added medicine to vector store: {medicine_name}")
            return True
            
        except Exception as e:
            logger.error(f"Error adding medicine {medicine_name}: {e}")
            return False
    
    def add_medicines_batch(self, medicines: Dict[str, Dict]) -> int:
        """
        Add multiple medicines to the vector store.
        
        Args:
            medicines: Dictionary of medicine_name: medicine_data
            
        Returns:
            Number of medicines successfully added
        """
        success_count = 0
        
        for medicine_name, medicine_data in medicines.items():
            if self.add_medicine(medicine_name, medicine_data):
                success_count += 1
        
        logger.info(f"Successfully added {success_count}/{len(medicines)} medicines")
        return success_count
    
    def search(self, query: str, top_k: int = 5) -> List[Dict]:
        """
        Search for relevant medicines based on query.
        
        Args:
            query: Search query text
            top_k: Number of top results to return
            
        Returns:
            List of medicine dictionaries with similarity scores
        """
        try:
            # Generate query embedding
            query_embedding = self.embedding_service.generate_query_embedding(query)
            
            if not query_embedding:
                logger.error("Failed to generate query embedding")
                return []
            
            # Search in collection
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k
            )
            
            # Parse results
            medicines = []
            if results['ids'] and results['ids'][0]:
                for i in range(len(results['ids'][0])):
                    metadata = results['metadatas'][0][i]
                    distance = results['distances'][0][i] if 'distances' in results else None
                    
                    medicine_data = json.loads(metadata['data'])
                    medicine_data['similarity_score'] = 1 - distance if distance else 1.0
                    medicine_data['medicine_name'] = metadata['medicine_name']
                    
                    medicines.append(medicine_data)
            
            logger.info(f"Found {len(medicines)} relevant medicines for query")
            return medicines
            
        except Exception as e:
            logger.error(f"Error searching vector store: {e}")
            return []
    
    def get_medicine_by_name(self, medicine_name: str) -> Optional[Dict]:
        """
        Get specific medicine by name.
        
        Args:
            medicine_name: Name of medicine to retrieve
            
        Returns:
            Medicine data dictionary or None
        """
        try:
            doc_id = medicine_name.lower().replace(" ", "_")
            result = self.collection.get(ids=[doc_id])
            
            if result['ids']:
                metadata = result['metadatas'][0]
                medicine_data = json.loads(metadata['data'])
                medicine_data['medicine_name'] = metadata['medicine_name']
                return medicine_data
            
            return None
            
        except Exception as e:
            logger.error(f"Error retrieving medicine {medicine_name}: {e}")
            return None
    
    def delete_medicine(self, medicine_name: str) -> bool:
        """
        Delete a medicine from the vector store.
        
        Args:
            medicine_name: Name of medicine to delete
            
        Returns:
            True if successful, False otherwise
        """
        try:
            doc_id = medicine_name.lower().replace(" ", "_")
            self.collection.delete(ids=[doc_id])
            logger.info(f"Deleted medicine: {medicine_name}")
            return True
        except Exception as e:
            logger.error(f"Error deleting medicine {medicine_name}: {e}")
            return False
    
    def clear_collection(self) -> bool:
        """
        Clear all data from the collection.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            self.client.delete_collection(name=self.collection_name)
            self.collection = self._get_or_create_collection()
            logger.info("Cleared vector store collection")
            return True
        except Exception as e:
            logger.error(f"Error clearing collection: {e}")
            return False
    
    def get_collection_count(self) -> int:
        """Get number of medicines in collection."""
        try:
            return self.collection.count()
        except:
            return 0
    
    def _create_document_text(self, medicine_name: str, medicine_data: Dict) -> str:
        """
        Create searchable document text from medicine data.
        
        Args:
            medicine_name: Name of medicine
            medicine_data: Medicine information dictionary
            
        Returns:
            Formatted text document
        """
        text_parts = [
            f"Medicine: {medicine_name}",
            f"Generic Name: {medicine_data.get('generic_name', '')}",
            f"Category: {medicine_data.get('category', '')}",
            f"Description: {medicine_data.get('description', '')}",
        ]
        
        # Add brand names
        if 'brand_names' in medicine_data:
            brands = ', '.join(medicine_data['brand_names'])
            text_parts.append(f"Brand Names: {brands}")
        
        # Add uses
        if 'uses' in medicine_data:
            uses = '. '.join(medicine_data['uses'])
            text_parts.append(f"Uses: {uses}")
        
        # Add active ingredients
        if 'active_ingredients' in medicine_data:
            text_parts.append(f"Active Ingredients: {medicine_data['active_ingredients']}")
        
        return '\n'.join(text_parts)


# Singleton instance
_vector_store = None


def get_vector_store() -> VectorStore:
    """Get or create VectorStore singleton instance."""
    global _vector_store
    if _vector_store is None:
        _vector_store = VectorStore()
    return _vector_store