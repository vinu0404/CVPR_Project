"""
Main Chainlit application for Medicine Information Assistant.
"""

import sys
from pathlib import Path

# Ensure project root is on the Python path when running via Chainlit
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import chainlit as cl

from config.chainlit_config import (
    get_ui_settings,
    get_welcome_message,
    get_error_messages
)
from src.ocr.textract_service import get_textract_service
from src.ocr.text_preprocessor import get_text_preprocessor
from src.llm.rag_pipeline import get_rag_pipeline
from src.utils.image_handler import get_image_handler
from src.utils.validators import validate_image
from src.utils.logger import get_logger
from src.vectordb.indexer import get_medicine_indexer

logger = get_logger(__name__)

# Initialize services
textract_service = get_textract_service()
text_preprocessor = get_text_preprocessor()
rag_pipeline = get_rag_pipeline()
image_handler = get_image_handler()

# Ensure vector store is populated with medicines
try:
    vector_store = rag_pipeline.vector_store
    if vector_store.get_collection_count() == 0:
        logger.info("Vector store empty. Indexing medicines from JSON...")
        medicine_indexer = get_medicine_indexer()
        indexed = medicine_indexer.index_all_medicines()
        if indexed:
            logger.info("Medicine indexing completed successfully")
        else:
            logger.warning("Medicine indexing did not add any entries. Please run scripts/setup_vectordb.py manually.")
    else:
        logger.info("Vector store already populated with medicines")
except Exception as indexing_error:
    logger.error(f"Failed to ensure vector store is populated: {indexing_error}")

# Get UI settings
ui_settings = get_ui_settings()
error_messages = get_error_messages()


@cl.on_chat_start
async def start():
    """Initialize chat session with welcome message."""
    try:
        logger.info("New chat session started")
        
        # Send welcome message
        welcome_msg = get_welcome_message()
        await cl.Message(content=welcome_msg).send()
        
        # Initialize session state
        cl.user_session.set("processing", False)
        
        logger.info("Chat session initialized successfully")
        
    except Exception as e:
        logger.error(f"Error in chat start: {e}")
        await cl.Message(
            content="❌ Error initializing application. Please refresh the page."
        ).send()


@cl.on_message
async def main(message: cl.Message):
    """
    Handle incoming messages (file uploads).
    Since we're upload-only, this mainly handles files.
    """
    try:
        # Check if there are any files
        if not message.elements:
            await cl.Message(
                content="📤 Please upload a medicine photo using the attachment button above."
            ).send()
            return
        
        # Check if already processing
        if cl.user_session.get("processing"):
            await cl.Message(
                content="⏳ Still processing previous image. Please wait..."
            ).send()
            return
        
        # Set processing flag
        cl.user_session.set("processing", True)
        
        # Process each uploaded file
        for element in message.elements:
            if isinstance(element, cl.Image):
                await process_medicine_image(element)
        
        # Reset processing flag
        cl.user_session.set("processing", False)
        
    except Exception as e:
        logger.error(f"Error in main handler: {e}")
        cl.user_session.set("processing", False)
        await cl.Message(
            content=error_messages["api_error"]
        ).send()


async def process_medicine_image(image_element: cl.Image):
    """
    Process uploaded medicine image through the full pipeline.
    
    Args:
        image_element: Chainlit Image element
    """
    try:
        logger.info(f"Processing image: {image_element.name}")
        
        # Step 1: Validate image
        await cl.Message(content="🔍 **Step 1:** Validating image...").send()
        
        # Read image bytes
        with open(image_element.path, 'rb') as f:
            image_bytes = f.read()
        
        # Validate format and size
        is_valid, error_msg = validate_image(image_element.name, len(image_bytes))
        if not is_valid:
            await cl.Message(content=f"{error_messages['invalid_format']}\n\nDetails: {error_msg}").send()
            return
        
        # Validate image content
        is_valid, error_msg = image_handler.validate_image(image_bytes)
        if not is_valid:
            await cl.Message(content=f"{error_messages['invalid_format']}\n\nDetails: {error_msg}").send()
            return
        
        logger.info("Image validation passed")
        
        # Step 2: Extract text using Textract
        await cl.Message(content="📝 **Step 2:** Extracting text from image...").send()
        
        result = textract_service.extract_text_from_bytes(image_bytes)
        
        if not result['success']:
            logger.error(f"OCR failed: {result.get('error')}")
            await cl.Message(content=error_messages['ocr_failed']).send()
            return
        
        extracted_text = result['full_text']
        confidence = result['confidence']
        
        logger.info(f"Text extracted successfully (confidence: {confidence}%)")
        
        # Show extracted text info
        await cl.Message(
            content=f"✅ **Text extracted successfully!**\n\nConfidence: {confidence}%\nLines detected: {len(result['lines'])}"
        ).send()
        
        # Step 3: Preprocess text
        await cl.Message(content="🔄 **Step 3:** Processing extracted text...").send()
        
        preprocessed_info = text_preprocessor.extract_key_information(extracted_text)
        
        # Show extracted information
        info_parts = []
        if preprocessed_info['potential_names']:
            info_parts.append(f"**Potential Medicine:** {', '.join(preprocessed_info['potential_names'][:3])}")
        if preprocessed_info['dosage_info']:
            dosage = preprocessed_info['dosage_info']
            if 'strength' in dosage:
                info_parts.append(f"**Strength:** {dosage['strength']}")
        
        if info_parts:
            await cl.Message(content="📊 **Extracted Information:**\n\n" + "\n".join(info_parts)).send()
        
        # Step 4: Generate response using RAG
        await cl.Message(content="🤖 **Step 4:** Analyzing medicine information...").send()
        
        # Create a streaming message
        msg = cl.Message(content="")
        await msg.send()
        
        # Stream the response
        full_response = ""
        for chunk in rag_pipeline.process_medicine_image_text(extracted_text, top_k=3):
            full_response += chunk
            await msg.stream_token(chunk)
        
        # Finalize the message
        await msg.update()
        
        logger.info("Medicine information generated successfully")
        
        # Offer to process another image
        await cl.Message(
            content="\n\n---\n\n📸 **Want to check another medicine?** Upload a new photo above!"
        ).send()
        
    except Exception as e:
        logger.error(f"Error processing medicine image: {e}")
        await cl.Message(
            content=f"{error_messages['api_error']}\n\nError details: {str(e)}"
        ).send()


@cl.on_stop
def on_stop():
    """Handle session stop."""
    logger.info("Chat session stopped")


@cl.on_chat_end
def on_chat_end():
    """Handle chat end."""
    logger.info("Chat session ended")


if __name__ == "__main__":
    # This won't be executed when running with chainlit run
    # but useful for imports
    logger.info("Chainlit app module loaded")