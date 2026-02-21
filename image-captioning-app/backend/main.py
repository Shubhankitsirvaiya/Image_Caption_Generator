"""
FastAPI backend server for image captioning API
Handles image upload, model inference, and returns captions
"""

# Import FastAPI framework for building REST API
from fastapi import FastAPI, UploadFile, File, HTTPException
# Import CORS middleware: allows cross-origin requests from frontend on different port
from fastapi.middleware.cors import CORSMiddleware
# Import BaseModel and Field for request/response validation and documentation
from pydantic import BaseModel, Field
# Import List type for type hints (list of objects)
from typing import List
# Import logging module for creating log messages
import logging
# Import time module for measuring execution time
import time
# Import datetime for timestamping
from datetime import datetime
# Import os module for file/path operations
import os
# Import sys module for system-level operations
import sys

# Add parent directory to Python path so we can import local modules
# __file__ = current file path → dirname = directory → dirname = parent directory
# This allows "from models.caption_model import ..." to work
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import model loading function from local models module
from models.caption_model import load_captioner
# Import application settings from local utils config
from utils.config import settings
# Import image processing utilities from local utils module
from utils.image_utils import ImageProcessor

# Configure logging: shows timestamp, level, and message
# level=INFO means show INFO+ level messages (also WARNING, ERROR, CRITICAL)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
# Create logger object for this module
logger = logging.getLogger(__name__)

# Initialize FastAPI application instance
# title shown in API documentation
# version shown in API documentation
app = FastAPI(title="Image Captioning API", version="1.0.0")

# Add CORS middleware: allows frontend to make HTTP requests from different domain/port
# allow_origins=["*"]: accept requests from any origin (not secure for production)
# allow_methods=["*"]: allow all HTTP methods (GET, POST, etc.)
# allow_headers=["*"]: allow all custom headers
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

# Initialize global captioner variable
# This will hold the loaded ViT-GPT2 model (loaded in startup event)
captioner = None


# ==================== REQUEST/RESPONSE MODELS ====================

# Define CaptionRequest model: validates incoming API request data from frontend
class CaptionRequest(BaseModel):
    """
    Pydantic model for caption generation request parameters
    Validates and documents all user-provided settings
    """
    # max_length: Maximum tokens (words) in generated caption
    # Field() adds validation: must be between 10-200 (ge=greater or equal, le=less or equal)
    # Default=50 means 30-40 words average (reasonable caption length)
    max_length: int = Field(50, ge=10, le=200, description="Max tokens (10-200)")
    # temperature: Controls randomness/creativity in text generation
    # Field() validates: must be between 0.1-2.0
    # Default=0.7: balanced between deterministic and creative (standard choice)
    temperature: float = Field(0.7, ge=0.1, le=2.0, description="Randomness (0.1-2.0)")
    # top_p: Nucleus sampling parameter (keeps top P% probable tokens)
    # Field() validates: must be between 0.1-1.0
    # Default=0.9: keeps 90% probable tokens (filters out unlikely words)
    top_p: float = Field(0.9, ge=0.1, le=1.0, description="Nucleus sampling (0.1-1.0)")
    # num_captions: How many different captions to generate
    # Field() validates: must be between 1-5
    # Default=1: only generate one caption (faster)
    num_captions: int = Field(1, ge=1, le=5, description="Number of captions (1-5)")
    # prompt: Optional text to guide caption generation (reserved for future use)
    # Field() default is empty string
    # Currently unused but kept for API forward-compatibility
    prompt: str = Field("", description="Optional: guide text generation")


# Define CaptionResponse model: structure of API response to frontend
class CaptionResponse(BaseModel):
    """
    Pydantic model for caption generation response
    Automatically validates response data before sending to client
    """
    # captions: List of generated caption strings (can be 1-5 depending on request)
    captions: List[str]
    # processing_time_ms: How long caption generation took (in milliseconds)
    # Helps frontend show user how fast the API is
    processing_time_ms: float
    # image_size: Original image dimensions as tuple (width, height)
    # Useful for frontend to verify image was received correctly
    image_size: tuple


# ==================== STARTUP/SHUTDOWN EVENTS ====================

# FastAPI decorator: runs function once when server starts (before any requests)
@app.on_event("startup")
async def startup():
    """
    Initialize model on server startup (runs exactly once)
    Happens before server accepts first request
    """
    # Declare global keyword so we can modify global captioner variable
    global captioner
    # Log startup process beginning
    logger.info("Loading ViT-GPT2 model...")
    # Call load_captioner function: creates CLIPGPTCaptioner instance
    # This downloads/loads ViT+GPT2 models from HuggingFace (~634MB first time)
    # Subsequent startups use cached local copy (much faster)
    captioner = load_captioner(settings.clip_model_name)
    # Log successful model loading
    logger.info("✅ Model loaded successfully!")


# FastAPI decorator: runs function when server shuts down
@app.on_event("shutdown")
async def shutdown():
    """
    Clean up GPU memory when server stops
    Prevents memory leaks in long-running server
    """
    # Import torch locally (only needed for shutdown)
    import torch
    # Clear GPU cache: releases model tensors from GPU memory
    # Important if running other GPU applications after this API stops
    torch.cuda.empty_cache()
    # Log shutdown completion
    logger.info("Shutdown complete")


# ==================== API ENDPOINTS ====================

# FastAPI decorator: defines GET HTTP endpoint at path "/health"
@app.get("/health")
async def health_check():
    """
    Health check endpoint: tells client if API is running and ready
    Use this to verify server is alive before sending requests
    """
    # Return JSON object with status information
    return {
        # status field: should be "healthy" if working properly
        "status": "healthy",
        # timestamp field: current time in ISO format (for checking freshness)
        "timestamp": datetime.now().isoformat(),
        # model_loaded field: True if captioner model is loaded and ready
        "model_loaded": captioner is not None
    }


# FastAPI decorator: defines POST HTTP endpoint at path "/caption"
# response_model=CaptionResponse: FastAPI validates return value matches CaptionResponse schema
@app.post("/caption", response_model=CaptionResponse)
async def generate_caption(
    # file: uploaded image file from user (required, shown by ...)
    # File() indicates this is a file upload in multipart/form-data format
    file: UploadFile = File(...),
    # request: caption generation parameters (optional, uses defaults if not provided)
    # CaptionRequest() body of POST request (JSON parameters)
    request: CaptionRequest = CaptionRequest()
):
    """
    Generate captions for a single uploaded image
    Returns list of captions with processing time and image metadata
    """
    # Record current time: used later to calculate processing time
    start_time = time.time()
    
    # Use try-except to catch errors and return HTTP error response
    try:
        # Define set of allowed file extensions (lowercase)
        supported_ext = {".jpg", ".jpeg", ".png", ".gif", ".webp"}
        # Extract file extension from uploaded filename (e.g., ".jpg")
        # os.path.splitext splits "photo.jpg" → ("photo", ".jpg")
        # [1] gets the extension part
        # .lower() converts to lowercase for comparison
        file_ext = os.path.splitext(file.filename)[1].lower()
        # Check if file extension is in supported list
        # If not supported, raise 400 Bad Request HTTP error
        if file_ext not in supported_ext:
            raise HTTPException(status_code=400, detail=f"Unsupported file type: {file_ext}")
        
        # Read entire uploaded file into memory as bytes
        # await needed because file.read() is asynchronous (non-blocking)
        contents = await file.read()
        # Load bytes into PIL Image object
        # ImageProcessor.load_image converts bytes → RGB PIL Image
        image = ImageProcessor.load_image(contents)
        # Store original image dimensions before resizing
        # Used in response to show original image size
        original_size = image.size
        
        # Resize image for efficiency (large images slow GPU)
        # ImageProcessor.resize_image keeps aspect ratio but limits to max_size
        # Default max_size=1024 means max dimension is 1024 pixels
        image = ImageProcessor.resize_image(image, max_size=settings.image_max_size)
        
        # Call model to generate captions
        # Pass image and all user parameters from request object
        captions = captioner.generate_caption(
            # image: PIL Image to generate captions for
            image,
            # max_length: from user slider (10-200 tokens)
            max_length=request.max_length,
            # temperature: from user slider (0.1-2.0 randomness)
            temperature=request.temperature,
            # top_p: from user slider (0.1-1.0 sampling)
            top_p=request.top_p,
            # num_captions: from user slider (1-5 captions)
            num_captions=request.num_captions,
            # prompt: from user text input (reserved for future use)
            prompt=request.prompt
        )
        
        # Calculate elapsed time in milliseconds
        # time.time() returns current time in seconds
        # (end_time - start_time) = duration in seconds
        # * 1000 converts to milliseconds
        processing_time = (time.time() - start_time) * 1000
        
        # Log successful caption generation with timing info
        logger.info(f"✅ Caption generated in {processing_time:.2f}ms")
        
        # Return successful response with captions and metadata
        # CaptionResponse validates data matches schema before sending
        return CaptionResponse(
            # captions: list of generated caption strings
            captions=captions,
            # processing_time_ms: rounded to 2 decimal places
            processing_time_ms=round(processing_time, 2),
            # image_size: original image dimensions tuple
            image_size=original_size
        )
    
    # If HTTPException raised above, re-raise it (preserve HTTP error code)
    except HTTPException:
        raise
    # Catch any other exceptions (model errors, file read errors, etc.)
    except Exception as e:
        # Log error message with exception details
        logger.error(f"❌ Error: {str(e)}")
        # Return 500 Internal Server Error with error message
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


# FastAPI decorator: defines POST endpoint for batch image processing
@app.post("/caption/batch")
async def batch_caption(
    # files: list of uploaded image files (multiple=True, required)
    # File(...) indicates multipart form upload
    files: List[UploadFile] = File(...)
):
    """
    Generate captions for multiple images in one request
    Processes images sequentially (one at a time)
    Returns results array with success/error status for each file
    """
    # Initialize empty list to store results for all files
    results = []
    
    # Loop through each uploaded file
    for file in files:
        # Use try-except to continue processing even if one file fails
        try:
            # Read file bytes into memory
            contents = await file.read()
            # Convert bytes to PIL Image
            image = ImageProcessor.load_image(contents)
            # Resize image for efficient processing
            image = ImageProcessor.resize_image(image, max_size=settings.image_max_size)
            # Generate single caption for this image
            # num_captions=1: only one caption per image in batch mode
            captions = captioner.generate_caption(image, num_captions=1)
            
            # Add successful result for this file
            results.append({
                # filename: original uploaded filename (for identification)
                "filename": file.filename,
                # captions: list with generated captions
                "captions": captions,
                # success flag: True indicates this file processed successfully
                "success": True
            })
            # Log successful processing
            logger.info(f"✅ Processed: {file.filename}")
        
        # Catch errors for individual file (doesn't stop processing other files)
        except Exception as e:
            # Log error details
            logger.error(f"❌ Error processing {file.filename}: {str(e)}")
            # Add failed result for this file
            results.append({
                # filename: original filename for identification
                "filename": file.filename,
                # error: error message describing what went wrong
                "error": str(e),
                # success flag: False indicates this file had an error
                "success": False
            })
    
    # Return results for all files
    return {
        # results: array of result objects (one per file)
        "results": results,
        # total: count of how many files were processed
        "total": len(files)
    }


# FastAPI decorator: defines GET endpoint at root path "/"
@app.get("/")
async def root():
    """
    Root endpoint: returns API information and available endpoints
    Useful for frontend to discover API capabilities
    """
    # Return JSON object with API info
    return {
        # message: human-readable description
        "message": "Image Captioning API",
        # docs: URL to auto-generated interactive API documentation (Swagger)
        # Visit this URL to test endpoints interactively
        "docs": "/docs",
        # endpoints: object listing all available API routes
        "endpoints": {
            # caption: single image caption endpoint
            "caption": "POST /caption",
            # batch: multiple image caption endpoint
            "batch": "POST /caption/batch",
            # health: health check endpoint
            "health": "GET /health"
        }
    }


# ==================== ENTRY POINT ====================

# Check if this file is run directly (not imported as module)
if __name__ == "__main__":
    # Import uvicorn: ASGI server that runs FastAPI app
    import uvicorn
    # Log startup message showing where API will be accessible
    logger.info(f"Starting server on {settings.api_host}:{settings.api_port}")
    # Start uvicorn server
    # "main:app" means: load app object from main module
    # host/port: from settings (default localhost:8000)
    # reload=False: don't auto-reload on code changes (not needed in production)
    uvicorn.run("main:app", host=settings.api_host, port=settings.api_port, reload=False)

