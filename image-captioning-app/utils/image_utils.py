"""
Image Processing Utilities for loading, resizing, and converting images
Handles multiple input types and maintains aspect ratio
"""

# Import PIL.Image: main interface for image operations
from PIL import Image
# Import io module: provides BytesIO for in-memory file operations
import io
# Import logging module: for debug/error messages
import logging
# Import Path: object-oriented filesystem path handling
from pathlib import Path

# Create logger instance for this module
logger = logging.getLogger(__name__)


# Define ImageProcessor class: contains static utility methods for image handling
class ImageProcessor:
    """Utility class for image loading, resizing, and format conversion"""
    
    # Static method: can be called without instantiating class (ImageProcessor.load_image())
    @staticmethod
    def load_image(image_source) -> Image.Image:
        """
        Load image from multiple source types (PIL Image, file path, or bytes)
        Always returns image in RGB color mode
        
        Args:
            image_source: PIL Image object, file path string, or raw bytes
            
        Returns:
            PIL Image object in RGB mode (ready for model inference)
        """
        # Use try-except to gracefully handle loading errors
        try:
            # Check if input is already a PIL Image object
            if isinstance(image_source, Image.Image):
                # If already PIL Image, convert to RGB mode if needed
                # RGB mode required for JPEG and model inference
                return image_source.convert("RGB") if image_source.mode != "RGB" else image_source
            
            # Check if input is a string (file path)
            if isinstance(image_source, str):
                # Convert string to Path object for filesystem operations
                # Check if file exists at given path
                if not Path(image_source).exists():
                    # If file doesn't exist, raise error with path
                    raise FileNotFoundError(f"File not found: {image_source}")
                # Open image file at path and convert to RGB mode
                return Image.open(image_source).convert("RGB")
            
            # Check if input is bytes (raw image data)
            if isinstance(image_source, bytes):
                # Wrap bytes in BytesIO buffer for file-like interface
                # Image.open expects file-like object, not raw bytes
                img = Image.open(io.BytesIO(image_source))
                # Convert to RGB mode and return
                return img.convert("RGB")
            
            # If input type not recognized, raise error
            raise ValueError(f"Unsupported type: {type(image_source)}")
        
        # Catch any errors during image loading
        except Exception as e:
            # Log error message
            logger.error(f"Error loading image: {str(e)}")
            # Re-raise as ValueError with context
            raise ValueError(f"Cannot load image: {str(e)}")
    
    # Static method for resizing with aspect ratio preservation
    @staticmethod
    def resize_image(image: Image.Image, max_size: int = 1024) -> Image.Image:
        """
        Resize image while maintaining aspect ratio
        Used to reduce image size for faster GPU processing
        
        Args:
            image: PIL Image object to resize
            max_size: Maximum width or height in pixels (default 1024)
            
        Returns:
            Resized PIL Image (or original if already smaller)
        """
        # Use try-except for error handling
        try:
            # Get image dimensions: (width, height)
            width, height = image.size
            
            # Calculate scaling factor to fit within max_size
            # min() ensures we scale down both dimensions proportionally
            # If width > height, scale by width/max_size; if height > width, scale by height/max_size
            scale = min(max_size / width, max_size / height)
            
            # If scale >= 1, image is already smaller than max_size
            # Don't upscale small images (causes quality loss)
            if scale >= 1:
                return image
            
            # Calculate new dimensions preserving aspect ratio
            # Multiply current dimensions by scale factor
            new_size = (int(width * scale), int(height * scale))
            
            # Resize using LANCZOS resampling (highest quality downsampling method)
            # LANCZOS produces best results for image reduction
            resized = image.resize(new_size, Image.Resampling.LANCZOS)
            # Log resize operation details
            logger.info(f"Resized from {image.size} to {resized.size}")
            # Return resized image
            return resized
        
        # Catch any errors during resizing
        except Exception as e:
            # Log error message
            logger.error(f"Error resizing: {str(e)}")
            # Re-raise exception so caller knows resize failed
            raise
    
    # Static method for converting PIL Image to bytes
    @staticmethod
    def image_to_bytes(image: Image.Image) -> bytes:
        """
        Convert PIL Image to JPEG bytes for storage or transmission
        
        Args:
            image: PIL Image object
            
        Returns:
            Image as compressed JPEG bytes
        """
        # Use try-except for error handling
        try:
            # Create BytesIO buffer in memory (no disk file needed)
            # This acts as a file object that stores bytes in RAM
            buffer = io.BytesIO()
            
            # Check if image has alpha channel or palette (JPEG doesn't support)
            # RGBA: has transparency alpha channel
            # LA: grayscale with alpha
            # P: indexed color (palette mode)
            if image.mode in ("RGBA", "LA", "P"):
                # Convert to RGB: removes transparency/palette
                # Transparent pixels become white background
                image = image.convert("RGB")
            
            # Save image to buffer as JPEG format
            # quality=85: compress to 85% quality (good balance of size vs quality)
            image.save(buffer, format="JPEG", quality=85)
            # Reset buffer position to start (required before reading)
            buffer.seek(0)
            # Return buffer contents as bytes
            return buffer.getvalue()
        
        # Catch any errors during conversion
        except Exception as e:
            # Log error message
            logger.error(f"Error converting to bytes: {str(e)}")
            # Re-raise exception
            raise

