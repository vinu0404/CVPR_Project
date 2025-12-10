"""
RAG (Retrieval-Augmented Generation) pipeline for medicine information.
"""

from typing import Dict, List, Iterator, Optional
from src.utils.logger import get_logger
from src.vectordb.vector_store import get_vector_store
from .gemini_service import get_gemini_service
from .prompt_templates import PromptTemplates

logger = get_logger(__name__)


class RAGPipeline:
    """RAG pipeline for retrieving and generating medicine information."""
    
    def __init__(self):
        """Initialize RAG pipeline."""
        self.vector_store = get_vector_store()
        self.gemini_service = get_gemini_service()
        self.prompt_templates = PromptTemplates()
        logger.info("RAG pipeline initialized")
    
    def process_medicine_image_text(
        self, 
        extracted_text: str, 
        top_k: int = 3
    ) -> Iterator[str]:
        """
        Process extracted text from medicine image and generate streaming response.
        
        Args:
            extracted_text: Text extracted from medicine image
            top_k: Number of similar medicines to retrieve
            
        Yields:
            Response text chunks
        """
        try:
            logger.info("Starting RAG pipeline for medicine identification")
            
            # Step 1: Search for similar medicines
            logger.debug("Searching vector database")
            logger.info(f"Extracted text for search: {extracted_text[:100]}...")
            similar_medicines = self.vector_store.search(extracted_text, top_k=top_k)
            
            if not similar_medicines:
                logger.warning("No similar medicines found in database")
                prompt = self.prompt_templates.no_medicine_found_prompt(extracted_text)
            else:
                logger.info(f"Found {len(similar_medicines)} similar medicines")
                prompt = self.prompt_templates.medicine_identification_prompt(
                    extracted_text, 
                    similar_medicines
                )
            
            # Step 2: Generate streaming response
            logger.debug("Generating streaming response from Gemini")
            for chunk in self.gemini_service.generate_text_stream(prompt):
                yield chunk
            
            # Add disclaimer at the end
            yield "\n\n" + self.prompt_templates.safety_disclaimer()
            
            logger.info("RAG pipeline completed successfully")
            
        except Exception as e:
            logger.error(f"Error in RAG pipeline: {e}")
            yield f"\n\n❌ Error processing medicine information: {str(e)}"
    
    def answer_medicine_query(
        self, 
        query: str, 
        top_k: int = 3
    ) -> Iterator[str]:
        """
        Answer a general medicine query using RAG.
        
        Args:
            query: User's question about medicines
            top_k: Number of relevant medicines to retrieve
            
        Yields:
            Response text chunks
        """
        try:
            logger.info(f"Processing medicine query: {query[:50]}...")
            
            # Search for relevant medicines
            relevant_medicines = self.vector_store.search(query, top_k=top_k)
            
            if not relevant_medicines:
                logger.warning("No relevant medicines found for query")
                yield "I couldn't find specific information about that medicine in our database. Could you please provide more details or check the spelling?"
                return
            
            # Generate prompt
            prompt = self.prompt_templates.medicine_query_prompt(
                query, 
                relevant_medicines
            )
            
            # Generate streaming response
            for chunk in self.gemini_service.generate_text_stream(prompt):
                yield chunk
            
            # Add disclaimer
            yield "\n\n" + self.prompt_templates.safety_disclaimer()
            
            logger.info("Query answered successfully")
            
        except Exception as e:
            logger.error(f"Error answering query: {e}")
            yield f"\n\n❌ Error: {str(e)}"
    
    def get_medicine_details(self, medicine_name: str) -> Optional[Dict]:
        """
        Get detailed information about a specific medicine.
        
        Args:
            medicine_name: Name of the medicine
            
        Returns:
            Medicine data dictionary or None
        """
        try:
            logger.info(f"Retrieving details for medicine: {medicine_name}")
            medicine_data = self.vector_store.get_medicine_by_name(medicine_name)
            
            if medicine_data:
                logger.info(f"Found medicine: {medicine_name}")
            else:
                logger.warning(f"Medicine not found: {medicine_name}")
            
            return medicine_data
            
        except Exception as e:
            logger.error(f"Error retrieving medicine details: {e}")
            return None
    
    def compare_medicines(
        self, 
        medicine_names: List[str]
    ) -> Iterator[str]:
        """
        Compare multiple medicines.
        
        Args:
            medicine_names: List of medicine names to compare
            
        Yields:
            Comparison response chunks
        """
        try:
            logger.info(f"Comparing medicines: {medicine_names}")
            
            # Retrieve medicine data
            medicines_data = []
            for name in medicine_names:
                data = self.get_medicine_details(name)
                if data:
                    medicines_data.append(data)
            
            if len(medicines_data) < 2:
                yield "I need at least 2 valid medicines to compare. Please check the medicine names."
                return
            
            # Generate comparison prompt
            prompt = self.prompt_templates.medicine_comparison_prompt(
                medicine_names,
                medicines_data
            )
            
            # Generate streaming response
            for chunk in self.gemini_service.generate_text_stream(prompt):
                yield chunk
            
            # Add disclaimer
            yield "\n\n" + self.prompt_templates.safety_disclaimer()
            
            logger.info("Medicine comparison completed")
            
        except Exception as e:
            logger.error(f"Error comparing medicines: {e}")
            yield f"\n\n❌ Error: {str(e)}"
    
    def check_interaction(
        self, 
        medicine1_name: str, 
        medicine2_name: str
    ) -> Iterator[str]:
        """
        Check potential interactions between two medicines.
        
        Args:
            medicine1_name: First medicine name
            medicine2_name: Second medicine name
            
        Yields:
            Interaction information chunks
        """
        try:
            logger.info(f"Checking interaction: {medicine1_name} vs {medicine2_name}")
            
            # Get medicine data
            medicine1 = self.get_medicine_details(medicine1_name)
            medicine2 = self.get_medicine_details(medicine2_name)
            
            if not medicine1 or not medicine2:
                yield "I couldn't find one or both medicines in the database. Please check the names."
                return
            
            # Generate interaction prompt
            prompt = self.prompt_templates.medicine_interaction_prompt(
                medicine1,
                medicine2
            )
            
            # Generate streaming response
            for chunk in self.gemini_service.generate_text_stream(prompt):
                yield chunk
            
            # Add strong disclaimer for interactions
            yield "\n\n" + self.prompt_templates.safety_disclaimer()
            yield "\n\n**⚠️ IMPORTANT:** Always consult your healthcare provider before taking multiple medications together."
            
            logger.info("Interaction check completed")
            
        except Exception as e:
            logger.error(f"Error checking interaction: {e}")
            yield f"\n\n❌ Error: {str(e)}"


# Singleton instance
_rag_pipeline = None


def get_rag_pipeline() -> RAGPipeline:
    """Get or create RAGPipeline singleton instance."""
    global _rag_pipeline
    if _rag_pipeline is None:
        _rag_pipeline = RAGPipeline()
    return _rag_pipeline