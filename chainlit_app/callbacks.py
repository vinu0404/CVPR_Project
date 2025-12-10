"""
Chainlit event callbacks and handlers.
"""

import chainlit as cl
from typing import Optional, Dict, Any
from src.utils.logger import get_logger

logger = get_logger(__name__)


async def on_error(error: Exception, context: Optional[Dict[str, Any]] = None):
    """
    Handle errors that occur during chat.
    
    Args:
        error: The exception that occurred
        context: Additional context about the error
    """
    try:
        logger.error(f"Error in chat: {error}", extra=context or {})
        
        error_message = f"""
❌ **An error occurred**

{str(error)}

Please try:
1. Uploading the image again
2. Using a clearer photo
3. Refreshing the page

If the problem persists, please contact support.
"""
        
        await cl.Message(content=error_message).send()
        
    except Exception as e:
        logger.error(f"Error in error handler: {e}")


async def on_timeout():
    """Handle session timeout."""
    try:
        logger.warning("Session timeout occurred")
        
        await cl.Message(
            content="""
⏱️ **Session Timeout**

Your session has been inactive for too long and has expired.

Please refresh the page to start a new session.
"""
        ).send()
        
    except Exception as e:
        logger.error(f"Error in timeout handler: {e}")


async def on_connection_lost():
    """Handle lost connection."""
    try:
        logger.warning("Connection lost")
        
        # User will see reconnection message from Chainlit
        
    except Exception as e:
        logger.error(f"Error in connection lost handler: {e}")


async def on_connection_restored():
    """Handle restored connection."""
    try:
        logger.info("Connection restored")
        
        await cl.Message(
            content="""
✅ **Connection Restored**

Your connection has been re-established. You can continue using the app.
"""
        ).send()
        
    except Exception as e:
        logger.error(f"Error in connection restored handler: {e}")


async def send_processing_feedback(step: str, status: str = "processing"):
    """
    Send processing feedback to user.
    
    Args:
        step: Description of current processing step
        status: Status indicator (processing, success, error)
    """
    try:
        icons = {
            "processing": "⏳",
            "success": "✅",
            "error": "❌",
            "warning": "⚠️"
        }
        
        icon = icons.get(status, "🔄")
        
        await cl.Message(content=f"{icon} {step}").send()
        
    except Exception as e:
        logger.error(f"Error sending feedback: {e}")


class FeedbackHandler:
    """Handler for user feedback on responses."""
    
    @staticmethod
    async def on_feedback(feedback: cl.Feedback):
        """
        Handle user feedback on a message.
        
        Args:
            feedback: Feedback object from Chainlit
        """
        try:
            logger.info(f"Received feedback: {feedback.value} for message {feedback.for_id}")
            
            # You can store this feedback in a database or analytics service
            # For now, we'll just log it
            
            if feedback.value == 1:
                # Positive feedback
                await cl.Message(
                    content="Thank you for your positive feedback! 😊"
                ).send()
            elif feedback.value == -1:
                # Negative feedback
                await cl.Message(
                    content="Thank you for your feedback. We're continuously working to improve! 🔧"
                ).send()
            
        except Exception as e:
            logger.error(f"Error handling feedback: {e}")


# Export handlers
__all__ = [
    'on_error',
    'on_timeout',
    'on_connection_lost',
    'on_connection_restored',
    'send_processing_feedback',
    'FeedbackHandler'
]