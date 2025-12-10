"""
Custom UI components and helpers for Chainlit app.
"""

import chainlit as cl
from typing import List, Dict, Optional
from src.utils.logger import get_logger

logger = get_logger(__name__)


class MedicineCard:
    """Component for displaying medicine information in a card format."""
    
    @staticmethod
    async def render(medicine_data: Dict) -> None:
        """
        Render a medicine information card.
        
        Args:
            medicine_data: Dictionary with medicine information
        """
        try:
            content = f"""
## 💊 {medicine_data.get('medicine_name', 'Unknown Medicine')}

**Generic Name:** {medicine_data.get('generic_name', 'N/A')}  
**Category:** {medicine_data.get('category', 'N/A')}

### 📋 Description
{medicine_data.get('description', 'No description available.')}

### 🎯 Uses
"""
            
            # Add uses
            uses = medicine_data.get('uses', [])
            for use in uses[:5]:  # Limit to 5 uses
                content += f"- {use}\n"
            
            # Add dosage if available
            if 'dosage' in medicine_data:
                content += "\n### 📏 Dosage\n"
                dosage = medicine_data['dosage']
                for key, value in dosage.items():
                    formatted_key = key.replace('_', ' ').title()
                    content += f"**{formatted_key}:** {value}\n"
            
            await cl.Message(content=content).send()
            
        except Exception as e:
            logger.error(f"Error rendering medicine card: {e}")


class StatusMessage:
    """Component for displaying status messages."""
    
    @staticmethod
    async def show_success(message: str) -> None:
        """Show success message."""
        await cl.Message(content=f"✅ **Success!** {message}").send()
    
    @staticmethod
    async def show_error(message: str) -> None:
        """Show error message."""
        await cl.Message(content=f"❌ **Error!** {message}").send()
    
    @staticmethod
    async def show_warning(message: str) -> None:
        """Show warning message."""
        await cl.Message(content=f"⚠️ **Warning!** {message}").send()
    
    @staticmethod
    async def show_info(message: str) -> None:
        """Show info message."""
        await cl.Message(content=f"ℹ️ {message}").send()


class ProgressIndicator:
    """Component for showing progress during processing."""
    
    def __init__(self, total_steps: int):
        """
        Initialize progress indicator.
        
        Args:
            total_steps: Total number of steps
        """
        self.total_steps = total_steps
        self.current_step = 0
        self.message: Optional[cl.Message] = None
    
    async def start(self, initial_message: str = "Starting..."):
        """Start progress indicator."""
        self.message = cl.Message(content=initial_message)
        await self.message.send()
    
    async def update(self, step_description: str):
        """
        Update progress to next step.
        
        Args:
            step_description: Description of current step
        """
        self.current_step += 1
        progress_percent = int((self.current_step / self.total_steps) * 100)
        
        # Create progress bar
        filled = int(progress_percent / 5)  # 20 segments
        bar = "█" * filled + "░" * (20 - filled)
        
        content = f"""
🔄 **Processing** ({self.current_step}/{self.total_steps})

{bar} {progress_percent}%

{step_description}
"""
        
        if self.message:
            await self.message.update(content=content)
    
    async def complete(self, final_message: str = "Complete!"):
        """Complete progress indicator."""
        if self.message:
            await self.message.update(content=f"✅ {final_message}")


class InstructionsPanel:
    """Component for displaying instructions."""
    
    @staticmethod
    async def show_upload_instructions() -> None:
        """Show upload instructions."""
        content = """
### 📸 How to Take a Good Medicine Photo

For best results, please ensure:

✅ **Good Lighting**
- Take the photo in bright, natural light
- Avoid shadows on the medicine label

✅ **Clear Focus**
- Make sure the text is sharp and readable
- Get close enough to read the label

✅ **Full Label**
- Capture the entire medicine label or box
- Include the medicine name and strength

✅ **Straight Angle**
- Hold the camera parallel to the label
- Avoid tilted or skewed angles

📤 **Upload your photo using the button above!**
"""
        await cl.Message(content=content).send()


class DisclaimerPanel:
    """Component for displaying medical disclaimer."""
    
    @staticmethod
    async def show() -> None:
        """Show medical disclaimer."""
        content = """
---

### ⚕️ Important Medical Disclaimer

**This information is for educational purposes only.**

- This app provides general information about medicines
- It should NOT replace professional medical advice
- Always consult your doctor or pharmacist before:
  - Starting any new medication
  - Stopping any current medication
  - Changing your dosage
  - Taking multiple medications together

**In case of emergency, contact your healthcare provider immediately.**

---
"""
        await cl.Message(content=content).send()


class ActionButtons:
    """Component for action buttons."""
    
    @staticmethod
    async def show_upload_another() -> None:
        """Show button to upload another image."""
        actions = [
            cl.Action(
                name="upload_another",
                value="upload",
                label="📸 Upload Another Medicine Photo",
                description="Check information for a different medicine"
            )
        ]
        
        await cl.Message(
            content="What would you like to do next?",
            actions=actions
        ).send()


class LoadingAnimation:
    """Component for showing loading animation."""
    
    @staticmethod
    async def show(message: str = "Processing...") -> cl.Message:
        """
        Show loading animation.
        
        Args:
            message: Loading message
            
        Returns:
            Message object for updating later
        """
        content = f"""
<div style="text-align: center; padding: 2rem;">
    <div class="loading-spinner"></div>
    <p style="margin-top: 1rem; color: #6B7280;">{message}</p>
</div>
"""
        msg = cl.Message(content=content)
        await msg.send()
        return msg


# Export components
__all__ = [
    'MedicineCard',
    'StatusMessage',
    'ProgressIndicator',
    'InstructionsPanel',
    'DisclaimerPanel',
    'ActionButtons',
    'LoadingAnimation'
]