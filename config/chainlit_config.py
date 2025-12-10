"""
Chainlit-specific configuration for medical UI/UX customization.
Handles theme, branding, and UI behavior settings.
"""

from typing import Dict, Any
from pathlib import Path


def get_chainlit_config() -> Dict[str, Any]:
    """
    Get Chainlit configuration dictionary.
    This will be used to customize the Chainlit UI for medical theme.
    """
    return {
        "telemetry": False,
        "session_timeout": 3600,
        "cache": False,
    }


def get_ui_settings() -> Dict[str, Any]:
    """
    Get UI-specific settings for medical theme customization.
    Used in the main Chainlit app for UI behavior.
    """
    return {
        # Branding
        "name": "Medicine Information Assistant",
        "description": "Upload medicine photos to get detailed information",
        
        # Medical Theme Colors
        "primary_color": "#0066CC",      # Medical blue
        "secondary_color": "#00A859",    # Medical green
        "background_color": "#F5F9FC",   # Light clinical background
        "text_color": "#1A1A1A",         # Dark text
        "accent_color": "#FF6B6B",       # Warning/alert red
        
        # UI Behavior
        "show_chat_input": False,        # Hide chat input (upload only)
        "show_readme_as_default": True,  # Show instructions by default
        "collapse_message_on_new": False,
        "default_expand_messages": True,
        
        # Upload Settings
        "max_files": 5,                   # Allow multiple image uploads
        "max_size_mb": 10,
        "accept_file_types": [
            "image/jpeg",
            "image/jpg", 
            "image/png",
            "image/webp"
        ],
        
        # Features
        "enable_feedback": True,          # Allow users to rate responses
        "enable_multi_modal": True,       # Enable image support
        "github_link": None,              # Optional: Add your GitHub repo
    }


def get_medical_theme_css() -> str:
    """
    Generate CSS for medical-themed UI.
    This will be injected into Chainlit's custom CSS.
    """
    return """
    /* Medical Theme Customization */
    
    :root {
        --medical-blue: #0066CC;
        --medical-green: #00A859;
        --medical-light-bg: #F5F9FC;
        --medical-card-bg: #FFFFFF;
        --medical-border: #E0E8F0;
        --medical-text: #1A1A1A;
        --medical-text-light: #6B7280;
        --medical-shadow: rgba(0, 102, 204, 0.1);
    }
    
    /* Main container */
    body {
        background: linear-gradient(135deg, #F5F9FC 0%, #E8F2F7 100%);
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    }
    
    /* Header styling */
    .app-header {
        background: var(--medical-card-bg);
        border-bottom: 2px solid var(--medical-border);
        box-shadow: 0 2px 8px var(--medical-shadow);
    }
    
    /* Upload area */
    .upload-container {
        background: var(--medical-card-bg);
        border: 2px dashed var(--medical-blue);
        border-radius: 16px;
        padding: 3rem;
        text-align: center;
        transition: all 0.3s ease;
        margin: 2rem auto;
        max-width: 600px;
    }
    
    .upload-container:hover {
        border-color: var(--medical-green);
        background: #F0F8FF;
        transform: translateY(-2px);
        box-shadow: 0 8px 24px var(--medical-shadow);
    }
    
    /* Upload icon/button styling */
    .upload-button {
        background: linear-gradient(135deg, var(--medical-blue) 0%, #0052A3 100%);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 1rem 2rem;
        font-size: 1.1rem;
        font-weight: 600;
        cursor: pointer;
        transition: all 0.3s ease;
        box-shadow: 0 4px 12px rgba(0, 102, 204, 0.3);
    }
    
    .upload-button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(0, 102, 204, 0.4);
    }
    
    /* Message/Response cards */
    .message-container {
        background: var(--medical-card-bg);
        border-radius: 12px;
        padding: 1.5rem;
        margin: 1rem 0;
        border-left: 4px solid var(--medical-blue);
        box-shadow: 0 2px 8px var(--medical-shadow);
    }
    
    /* Medicine info display */
    .medicine-info {
        background: linear-gradient(135deg, #FFFFFF 0%, #F8FCFF 100%);
        border: 1px solid var(--medical-border);
        border-radius: 12px;
        padding: 1.5rem;
        margin: 1rem 0;
    }
    
    .medicine-info h3 {
        color: var(--medical-blue);
        font-weight: 600;
        margin-bottom: 0.5rem;
        display: flex;
        align-items: center;
    }
    
    .medicine-info p {
        color: var(--medical-text);
        line-height: 1.6;
        margin: 0.5rem 0;
    }
    
    /* Loading spinner */
    .loading-spinner {
        border: 3px solid var(--medical-border);
        border-top: 3px solid var(--medical-blue);
        border-radius: 50%;
        width: 40px;
        height: 40px;
        animation: spin 1s linear infinite;
        margin: 2rem auto;
    }
    
    @keyframes spin {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
    }
    
    /* Success/Error indicators */
    .success-indicator {
        background: linear-gradient(135deg, #00A859 0%, #008A47 100%);
        color: white;
        padding: 0.75rem 1.5rem;
        border-radius: 8px;
        display: inline-block;
        margin: 1rem 0;
    }
    
    .error-indicator {
        background: linear-gradient(135deg, #FF6B6B 0%, #EE5555 100%);
        color: white;
        padding: 0.75rem 1.5rem;
        border-radius: 8px;
        display: inline-block;
        margin: 1rem 0;
    }
    
    /* Scrollbar customization */
    ::-webkit-scrollbar {
        width: 10px;
    }
    
    ::-webkit-scrollbar-track {
        background: var(--medical-light-bg);
    }
    
    ::-webkit-scrollbar-thumb {
        background: var(--medical-blue);
        border-radius: 5px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: #0052A3;
    }
    
    /* Hide chat input (we only want upload) */
    .chat-input-container {
        display: none !important;
    }
    
    /* Responsive design */
    @media (max-width: 768px) {
        .upload-container {
            padding: 2rem;
            margin: 1rem;
        }
        
        .medicine-info {
            padding: 1rem;
        }
    }
    """


def get_welcome_message() -> str:
    """
    Get welcome message for users.
    Displayed when they first open the app.
    """
    return """
    # 🏥 Welcome to Medicine Information Assistant
    
    ## How it works:
    1. **📸 Upload** a photo of your medicine cover or label
    2. **🔍 We extract** text using AI-powered OCR
    3. **💊 Get instant** detailed information about the medicine
    
    ## What you'll learn:
    - Medicine name and generic name
    - What it's used for
    - Dosage information
    - Side effects and precautions
    - Active ingredients
    
    ### 📤 Click below to upload your medicine photo
    
    *Supported formats: JPG, PNG, WEBP | Max size: 10MB*
    """


def get_processing_message() -> str:
    """Message shown while processing image."""
    return "🔄 **Processing your medicine photo...**\n\nExtracting text and analyzing medicine information..."


def get_error_messages() -> Dict[str, str]:
    """Standard error messages."""
    return {
        "invalid_format": "❌ **Invalid file format**\n\nPlease upload a JPG, PNG, or WEBP image.",
        "file_too_large": "❌ **File too large**\n\nMaximum file size is 10MB. Please upload a smaller image.",
        "ocr_failed": "❌ **Text extraction failed**\n\nCouldn't read text from the image. Please ensure:\n- Image is clear and well-lit\n- Text is visible and not blurry\n- Medicine label is in focus",
        "no_medicine_found": "⚠️ **No medicine information found**\n\nCouldn't identify medicine from the extracted text. Please try:\n- A clearer photo\n- Different angle showing medicine name\n- Front label of the medicine box",
        "api_error": "❌ **Service error**\n\nSomething went wrong. Please try again in a moment.",
    }


# Export all config functions
__all__ = [
    'get_chainlit_config',
    'get_ui_settings',
    'get_medical_theme_css',
    'get_welcome_message',
    'get_processing_message',
    'get_error_messages',
]