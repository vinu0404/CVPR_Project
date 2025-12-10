"""
Application settings and environment variable management.
Loads configuration from .env file using pydantic-settings.
"""

from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, validator
import os
from pathlib import Path


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )
    
    # AWS Textract Configuration
    AWS_ACCESS_KEY_ID: str = Field(..., description="AWS Access Key ID")
    AWS_SECRET_ACCESS_KEY: str = Field(..., description="AWS Secret Access Key")
    AWS_REGION: str = Field(default="us-east-1", description="AWS Region")
    
    # Gemini API Configuration
    GEMINI_API_KEY: str = Field(..., description="Google Gemini API Key")
    GEMINI_MODEL: str = Field(
        default="gemini-2.0-flash-exp",
        description="Gemini model to use"
    )
    GEMINI_EMBEDDING_MODEL: str = Field(
        default="models/embedding-001",
        description="Gemini embedding model"
    )
    GEMINI_TEMPERATURE: float = Field(
        default=0.1,
        ge=0.0,
        le=2.0,
        description="Temperature for generation"
    )
    GEMINI_MAX_OUTPUT_TOKENS: int = Field(
        default=2048,
        ge=1,
        le=8192,
        description="Maximum output tokens"
    )
    
    # Vector Database Configuration
    VECTOR_DB_TYPE: str = Field(
        default="chromadb",
        description="Type of vector database"
    )
    VECTOR_DB_PATH: str = Field(
        default="./data/vector_store",
        description="Path to vector database storage"
    )
    COLLECTION_NAME: str = Field(
        default="medicines",
        description="Collection name in vector DB"
    )
    
    # Application Configuration
    APP_NAME: str = Field(
        default="Medicine Information Assistant",
        description="Application name"
    )
    LOG_LEVEL: str = Field(
        default="INFO",
        description="Logging level"
    )
    MAX_IMAGE_SIZE_MB: int = Field(
        default=10,
        ge=1,
        le=50,
        description="Maximum image size in MB"
    )
    ALLOWED_IMAGE_FORMATS: str = Field(
        default="jpg,jpeg,png,webp",
        description="Comma-separated allowed image formats"
    )
    
    # Computed Properties
    @property
    def max_image_size_bytes(self) -> int:
        """Convert MB to bytes."""
        return self.MAX_IMAGE_SIZE_MB * 1024 * 1024
    
    @property
    def allowed_formats_list(self) -> List[str]:
        """Get list of allowed image formats."""
        return [fmt.strip().lower() for fmt in self.ALLOWED_IMAGE_FORMATS.split(',')]
    
    @property
    def project_root(self) -> Path:
        """Get project root directory."""
        return Path(__file__).parent.parent
    
    @property
    def data_dir(self) -> Path:
        """Get data directory path."""
        return self.project_root / "data"
    
    @property
    def medicines_json_path(self) -> Path:
        """Get medicines.json file path."""
        return self.data_dir / "medicines.json"
    
    @property
    def vector_db_full_path(self) -> Path:
        """Get full vector database path."""
        return self.project_root / self.VECTOR_DB_PATH.lstrip('./')
    
    @validator('LOG_LEVEL')
    def validate_log_level(cls, v):
        """Validate log level."""
        allowed_levels = ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']
        if v.upper() not in allowed_levels:
            raise ValueError(f"LOG_LEVEL must be one of {allowed_levels}")
        return v.upper()
    
    @validator('VECTOR_DB_TYPE')
    def validate_vector_db_type(cls, v):
        """Validate vector database type."""
        allowed_types = ['chromadb', 'pinecone', 'faiss']
        if v.lower() not in allowed_types:
            raise ValueError(f"VECTOR_DB_TYPE must be one of {allowed_types}")
        return v.lower()
    
    def create_directories(self):
        """Create necessary directories if they don't exist."""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.vector_db_full_path.mkdir(parents=True, exist_ok=True)
        (self.data_dir / "sample_images").mkdir(parents=True, exist_ok=True)


# Global settings instance
settings = Settings()

# Create necessary directories on import
settings.create_directories()


# Debug function to print settings (without sensitive data)
def print_settings_summary():
    """Print non-sensitive settings for debugging."""
    print(f"""
    ╔══════════════════════════════════════════════════════╗
    ║     Medicine Information App - Configuration         ║
    ╚══════════════════════════════════════════════════════╝
    
    Application:
      • Name: {settings.APP_NAME}
      • Log Level: {settings.LOG_LEVEL}
      • Max Image Size: {settings.MAX_IMAGE_SIZE_MB} MB
      • Allowed Formats: {', '.join(settings.allowed_formats_list)}
    
    AWS Textract:
      • Region: {settings.AWS_REGION}
      • Access Key: {settings.AWS_ACCESS_KEY_ID[:8]}...
    
    Gemini API:
      • Model: {settings.GEMINI_MODEL}
      • Embedding Model: {settings.GEMINI_EMBEDDING_MODEL}
      • Temperature: {settings.GEMINI_TEMPERATURE}
      • Max Tokens: {settings.GEMINI_MAX_OUTPUT_TOKENS}
    
    Vector Database:
      • Type: {settings.VECTOR_DB_TYPE}
      • Path: {settings.vector_db_full_path}
      • Collection: {settings.COLLECTION_NAME}
    
    Paths:
      • Project Root: {settings.project_root}
      • Data Directory: {settings.data_dir}
      • Medicines JSON: {settings.medicines_json_path}
    
    ══════════════════════════════════════════════════════
    """)


if __name__ == "__main__":
    # Test settings loading
    print_settings_summary()