"""
Gemini API service for text generation with streaming support.
"""

import google.generativeai as genai
from typing import Iterator, Optional, Dict
import asyncio

from config import settings
from src.utils.logger import get_logger

logger = get_logger(__name__)


class GeminiService:
    """Service for interacting with Google Gemini API."""
    
    def __init__(self):
        """Initialize Gemini service."""
        try:
            genai.configure(api_key=settings.GEMINI_API_KEY)
            
            # Configure generation settings
            self.generation_config = {
                'temperature': settings.GEMINI_TEMPERATURE,
                'max_output_tokens': settings.GEMINI_MAX_OUTPUT_TOKENS,
            }
            
            # Initialize model
            self.model = genai.GenerativeModel(
                model_name=settings.GEMINI_MODEL,
                generation_config=self.generation_config
            )
            
            logger.info(f"Gemini service initialized with model: {settings.GEMINI_MODEL}")
            
        except Exception as e:
            logger.error(f"Failed to initialize Gemini service: {e}")
            raise
    
    def generate_text(self, prompt: str) -> str:
        """
        Generate text response from prompt.
        
        Args:
            prompt: Input prompt
            
        Returns:
            Generated text response
        """
        try:
            logger.debug(f"Generating text for prompt length: {len(prompt)}")
            
            response = self.model.generate_content(prompt)
            
            if response.text:
                logger.info(f"Generated response length: {len(response.text)}")
                return response.text
            else:
                logger.warning("Empty response from Gemini")
                return ""
                
        except Exception as e:
            logger.error(f"Error generating text: {e}")
            raise
    
    def generate_text_stream(self, prompt: str) -> Iterator[str]:
        """
        Generate text response with streaming.
        
        Args:
            prompt: Input prompt
            
        Yields:
            Text chunks as they're generated
        """
        try:
            logger.debug(f"Starting streaming generation for prompt length: {len(prompt)}")
            
            response = self.model.generate_content(prompt, stream=True)
            
            for chunk in response:
                if chunk.text:
                    yield chunk.text
            
            logger.info("Streaming generation completed")
            
        except Exception as e:
            logger.error(f"Error in streaming generation: {e}")
            yield f"\n\n❌ Error generating response: {str(e)}"
    
    async def generate_text_stream_async(self, prompt: str) -> Iterator[str]:
        """
        Generate text response with async streaming.
        
        Args:
            prompt: Input prompt
            
        Yields:
            Text chunks as they're generated
        """
        try:
            logger.debug(f"Starting async streaming for prompt length: {len(prompt)}")
            
            response = await self.model.generate_content_async(prompt, stream=True)
            
            async for chunk in response:
                if chunk.text:
                    yield chunk.text
            
            logger.info("Async streaming completed")
            
        except Exception as e:
            logger.error(f"Error in async streaming: {e}")
            yield f"\n\n❌ Error generating response: {str(e)}"
    
    def generate_with_context(self, prompt: str, context: str) -> str:
        """
        Generate response with additional context.
        
        Args:
            prompt: User prompt
            context: Additional context information
            
        Returns:
            Generated text response
        """
        full_prompt = f"""Context Information:
{context}

User Query:
{prompt}

Please provide a detailed response based on the context above."""
        
        return self.generate_text(full_prompt)
    
    def generate_with_context_stream(self, prompt: str, context: str) -> Iterator[str]:
        """
        Generate streaming response with additional context.
        
        Args:
            prompt: User prompt
            context: Additional context information
            
        Yields:
            Text chunks as they're generated
        """
        full_prompt = f"""Context Information:
{context}

User Query:
{prompt}

Please provide a detailed response based on the context above."""
        
        return self.generate_text_stream(full_prompt)
    
    def count_tokens(self, text: str) -> int:
        """
        Count tokens in text.
        
        Args:
            text: Input text
            
        Returns:
            Token count
        """
        try:
            result = self.model.count_tokens(text)
            return result.total_tokens
        except Exception as e:
            logger.error(f"Error counting tokens: {e}")
            return 0


# Singleton instance
_gemini_service = None


def get_gemini_service() -> GeminiService:
    """Get or create GeminiService singleton instance."""
    global _gemini_service
    if _gemini_service is None:
        _gemini_service = GeminiService()
    return _gemini_service