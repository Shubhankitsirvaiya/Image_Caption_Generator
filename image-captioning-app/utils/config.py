"""
Configuration Management using Pydantic BaseSettings
Loads settings from environment variables and .env file
"""

# Import BaseSettings: Pydantic class for environment variable validation
from pydantic_settings import BaseSettings
# Import Path: object-oriented filesystem paths
from pathlib import Path


# Define Settings class: inherits from BaseSettings for auto env variable loading
class Settings(BaseSettings):
    """
    Application configuration loaded from environment variables (.env file)
    Pydantic automatically validates and type-converts all values
    """
    
    # ============ APP INFORMATION ============
    # app_name: display name of the application
    # Default: "Image Captioning API"
    # Shown in API documentation (/docs endpoint)
    app_name: str = "Image Captioning API"
    # app_version: semantic version number for API
    # Default: "1.0.0"
    # Shown in API documentation for tracking API compatibility
    app_version: str = "1.0.0"
    # debug: enable debug mode (additional logging, better error messages)
    # Default: False (disabled for production)
    # Should be True during development, False in production
    debug: bool = False
    
    # ============ MODEL CONFIGURATION ============
    # clip_model_name: identifier of vision encoder model
    # Default: "ViT-B/32" (Vision Transformer Base with 32px patches)
    # Currently not used with ViT-GPT2 (kept for forward compatibility)
    clip_model_name: str = "ViT-B/32"
    # device: where to run inference ("cuda" GPU or "cpu")
    # Default: "cuda" (GPU accelerated)
    # GPU is ~10x faster than CPU for image captioning
    # Falls back to CPU automatically if GPU not available
    device: str = "cuda"
    
    # ============ API SERVER CONFIGURATION ============
    # api_host: IP address to listen on
    # Default: "0.0.0.0" (all interfaces, allows external connections)
    # "127.0.0.1" would only allow localhost connections
    api_host: str = "0.0.0.0"
    # api_port: port number to listen on
    # Default: 8000
    # Access API at http://localhost:8000
    api_port: int = 8000
    # api_reload: auto-reload on code changes (development only)
    # Default: False (disabled for production)
    # Set to True during development for faster iteration
    api_reload: bool = False
    
    # ============ IMAGE PROCESSING CONFIGURATION ============
    # image_max_size: maximum dimension to resize images to
    # Default: 1024 pixels
    # Larger images = more GPU memory needed, slower processing
    # Standard choice: 1024x1024 balances quality and speed
    image_max_size: int = 1024
    # max_upload_size_mb: maximum file size users can upload
    # Default: 50 MB
    # Prevents out-of-memory errors from huge files
    max_upload_size_mb: int = 50
    
    # ============ FILESYSTEM PATHS ============
    # base_dir: root directory of project
    # Calculated from current file location:
    # __file__ = path to this config.py file
    # parent.parent = go up 2 directories (utils → project root)
    base_dir: Path = Path(__file__).parent.parent
    # data_dir: directory for data files (input/output)
    # Calculated relative to base_dir
    # Used for storing processed images, results, etc.
    data_dir: Path = base_dir / "data"
    # models_dir: directory for model files (if downloading externally)
    # Currently models auto-download from HuggingFace
    # But this directory is reserved for local model caching
    models_dir: Path = base_dir / "models"
    # logs_dir: directory for application log files
    # Used if file-based logging is enabled
    logs_dir: Path = base_dir / "logs"
    
    # ============ PYDANTIC CONFIGURATION ============
    class Config:
        """Pydantic configuration for BaseSettings"""
        # env_file: path to .env file with environment variables
        # Pydantic reads this file and loads values as env vars
        # .env file should be in project root directory
        env_file = ".env"
        # case_sensitive: treat env variable names as case-insensitive
        # Default False: so APP_NAME, app_name, App_Name all work
        # Makes it easier to use different naming conventions
        case_sensitive = False


# Create global settings instance
# This instance loads all values from .env file on import
# Used throughout application: from utils.config import settings
settings = Settings()


# Factory function to validate settings (currently minimal)
def validate_settings() -> bool:
    """
    Validate settings and create required directories
    Called at application startup to ensure environment is ready
    
    Returns:
        True if validation successful, raises RuntimeError otherwise
    """
    # Use try-except to catch filesystem errors
    try:
        # Loop through required directories list
        for directory in [settings.data_dir, settings.models_dir, settings.logs_dir]:
            # Create directory if it doesn't exist
            # parents=True: create parent directories if needed
            # exist_ok=True: don't error if directory already exists
            directory.mkdir(parents=True, exist_ok=True)
        # Return True to indicate success
        return True
    # Catch any filesystem errors
    except Exception as e:
        # Raise RuntimeError with error details
        raise RuntimeError(f"Settings validation failed: {str(e)}")

