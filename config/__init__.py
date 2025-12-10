"""
Configuration package for Medicine Information Extraction App.
Handles environment variables, app settings, and Chainlit configurations.
"""

from .settings import settings
from .chainlit_config import get_chainlit_config

__all__ = [
    'settings',
    'get_chainlit_config'
]

__version__ = '1.0.0'