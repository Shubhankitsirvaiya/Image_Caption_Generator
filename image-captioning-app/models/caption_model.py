"""
Image Captioning Model using ViT-GPT2 (Vision Transformer + GPT-2)
Encoder: ViT converts image pixels → 768-dim feature vectors
Decoder: GPT-2 converts features → natural language captions
"""

# Import os module for environment variable configuration
import os
# Set HuggingFace timeout to 600 seconds (10 minutes) for slow connections
# This prevents timeout errors when downloading ~634MB model files
os.environ['HF_HUB_DOWNLOAD_TIMEOUT'] = '600'

# Import PyTorch for tensor operations and GPU/CPU management
import torch
# Import model components from Hugging Face Transformers library
from transformers import VisionEncoderDecoderModel, ViTImageProcessor, GPT2Tokenizer
# Import PIL for image handling (PIL.Image objects)
from PIL import Image
# Import io for BytesIO buffer operations (not used here, but kept for compatibility)
import io
# Import logging module to create log messages for debugging
import logging

# Create logger instance with module name (appears in log output)
logger = logging.getLogger(__name__)


# Define CLIPGPTCaptioner class: encapsulates model loading and caption generation
class CLIPGPTCaptioner:
    """
    Wrapper class for ViT-GPT2 image captioning model
    Handles model initialization, image processing, and caption generation
    """
    
    # Constructor: runs when CLIPGPTCaptioner() is called
    def __init__(self):
        # Check if CUDA GPU is available; fallback to CPU if not
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        # Log which device will be used (GPU or CPU)
        logger.info(f"Using device: {self.device}")
        
        # Log model loading process start
        logger.info("Loading ViT-GPT2 image captioning model...")
        # Download and load pre-trained ViT-GPT2 model from HuggingFace hub
        # VisionEncoderDecoderModel combines ViT (encoder) + GPT-2 (decoder)
        # .from_pretrained() downloads model from Hugging Face if not cached locally
        # .to(self.device) moves model tensors to GPU or CPU
        self.model = VisionEncoderDecoderModel.from_pretrained("nlpconnect/vit-gpt2-image-captioning").to(self.device)
        
        # Log processor loading start
        logger.info("Loading ViT image processor...")
        # Load ViT image processor: handles image resizing, normalization, tensor conversion
        # This ensures images are in correct format for ViT encoder
        self.image_processor = ViTImageProcessor.from_pretrained("nlpconnect/vit-gpt2-image-captioning")
        
        # Log tokenizer loading start
        logger.info("Loading GPT-2 tokenizer...")
        # Load GPT-2 tokenizer: converts between text tokens and token IDs
        # Used for decoding model output (token IDs → words)
        self.tokenizer = GPT2Tokenizer.from_pretrained("nlpconnect/vit-gpt2-image-captioning")
        
        # Set GPT-2 pad token to end-of-sequence token
        # Padding token marks end of captions (needed for batch processing)
        self.tokenizer.pad_token = self.tokenizer.eos_token
        
        # Set model to evaluation mode: disables dropout and gradient computation
        # Inference mode: model doesn't learn, just predicts
        self.model.eval()
        # Log successful model loading
        logger.info("✅ ViT-GPT2 model loaded successfully!")
    
    # Generate_caption method: creates text descriptions for images
    def generate_caption(self, image: Image.Image, max_length: int = 50,
                        temperature: float = 0.7, top_p: float = 0.9,
                        num_captions: int = 1, prompt: str = "") -> list:
        """
        Generate one or more captions for a single image
        
        Args:
            image: PIL Image object (loaded image)
            max_length: Max tokens in caption (prevents overly long descriptions; e.g., 50 ≈ 30-40 words)
            temperature: Randomness level (0.1=deterministic, 0.7=balanced, 2.0=very creative)
            top_p: Nucleus sampling (0.9=keep top 90% probable tokens, prevents weird words)
            num_captions: How many different captions to generate (for diversity)
            prompt: Reserved for future guided generation (currently unused)
        
        Returns:
            List of generated caption strings
        """
        # Use try-except to catch and log any errors during caption generation
        try:
            # Initialize empty list to store generated captions
            captions = []
            
            # Loop num_captions times (generates different captions by random sampling)
            for _ in range(num_captions):
                # Process image with ViT image processor: converts PIL Image → PyTorch tensor
                # image_processor resizes, normalizes, converts to tensor format
                # return_tensors="pt" specifies PyTorch tensor format
                # .pixel_values extracts the processed image tensor
                # .to(self.device) moves tensor to GPU or CPU
                pixel_values = self.image_processor(images=image, return_tensors="pt").pixel_values.to(self.device)
                
                # Use torch.no_grad() context: disables gradient computation for faster inference
                # Inference doesn't need gradients (only for training)
                with torch.no_grad():
                    # Call model.generate(): uses ViT encoder + GPT-2 decoder to create captions
                    # pixel_values: image tensor from ViT processor
                    # max_length: stop generating after this many tokens
                    # temperature: control randomness (higher = more random)
                    # top_p: use nucleus sampling (only consider top P% probable tokens)
                    # do_sample=True: use sampling instead of greedy decoding (more natural phrases)
                    # num_beams=1: beam search width of 1 (single path, faster than beam search)
                    outputs = self.model.generate(
                        pixel_values,
                        max_length=max_length,
                        temperature=temperature,
                        top_p=top_p,
                        do_sample=True,
                        num_beams=1
                    )
                
                # Decode first output sequence: convert token IDs → text string
                # outputs[0]: first generated caption (tensor of token IDs)
                # skip_special_tokens=True: remove padding, start-of-sequence tokens
                caption = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
                # .strip(): remove leading/trailing whitespace
                caption = caption.strip()
                
                # Add generated caption to results list
                captions.append(caption)
            
            # Return list of all generated captions
            return captions
        
        # Catch any errors during generation and log them
        except Exception as e:
            # Log error message with exception details
            logger.error(f"Error generating caption: {str(e)}")
            # Re-raise exception so caller knows generation failed
            raise


# Factory function: creates and returns a captioner instance
def load_captioner(model_name: str = "vit-gpt2") -> CLIPGPTCaptioner:
    """
    Initialize and return a CLIPGPTCaptioner instance
    
    Args:
        model_name: Model identifier (currently unused, kept for API compatibility)
    
    Returns:
        Initialized CLIPGPTCaptioner object ready for caption generation
    """
    # Log that captioner initialization is starting
    logger.info("Loading ViT-GPT2 image captioner...")
    # Instantiate CLIPGPTCaptioner class (runs __init__, loads models)
    # Returns the initialized captioner object
    return CLIPGPTCaptioner()


