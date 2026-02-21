

"""
Demo script to test the Image Captioning Application
This script tests the API and caption generation functionality
"""

import os
import sys
import time
import requests
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.config import settings
from models.caption_model import load_captioner
from utils.image_utils import ImageProcessor
from PIL import Image
import numpy as np


def create_demo_image():
    """
    Create a simple demo image for testing (200x200 RGB image).
    If no internet, this creates a static image locally.
    
    Returns:
        PIL Image object
    """
    print("📸 Creating demo image...")
    
    # Create a simple PIL image with colored shapes
    img = Image.new('RGB', (400, 300), color='white')
    pixels = img.load()
    
    # Add some colored rectangles and circles for variation
    for i in range(100, 200):
        for j in range(50, 150):
            pixels[i, j] = (255, 0, 0)  # Red square
    
    for i in range(250, 350):
        for j in range(100, 200):
            pixels[i, j] = (0, 0, 255)  # Blue square
    
    return img


def test_model_loading():
    """Test if models can be loaded successfully"""
    print("\n" + "="*60)
    print("TEST 1: Model Loading")
    print("="*60)
    
    try:
        print(f"Loading CLIP+GPT model ({settings.clip_model_name})...")
        start_time = time.time()
        
        captioner = load_captioner(settings.clip_model_name)
        
        elapsed = time.time() - start_time
        print(f"✅ Models loaded successfully in {elapsed:.2f}s")
        print(f"   Device: {settings.device}")
        print(f"   Model: {settings.clip_model_name}+GPT-2")
        
        return captioner
    
    except Exception as e:
        print(f"❌ Failed to load models: {str(e)}")
        return None


def test_image_captioning(captioner):
    """Test image captioning functionality"""
    print("\n" + "="*60)
    print("TEST 2: Image Captioning")
    print("="*60)
    
    try:
        # Create demo image
        image = create_demo_image()
        print(f"Image created: {image.size}")
        
        # Generate caption
        print("Generating captions...")
        start_time = time.time()
        
        captions = captioner.generate_caption(
            image,
            max_length=settings.max_caption_length,
            temperature=settings.caption_temperature,
            top_p=settings.caption_top_p,
            num_captions=3
        )
        
        elapsed = time.time() - start_time
        
        print(f"✅ Captions generated in {elapsed:.2f}s")
        print("\nGenerated Captions:")
        for i, caption in enumerate(captions, 1):
            print(f"  {i}. {caption}")
        
        return True
    
    except Exception as e:
        print(f"❌ Caption generation failed: {str(e)}")
        return False


def test_image_analysis(captioner):
    """Test image analysis and CLIP embeddings"""
    print("\n" + "="*60)
    print("TEST 3: Image Analysis (CLIP Embeddings)")
    print("="*60)
    
    try:
        image = create_demo_image()
        
        print("Analyzing image with CLIP...")
        start_time = time.time()
        
        analysis = captioner.get_image_analysis(image)
        
        elapsed = time.time() - start_time
        
        print(f"✅ Analysis completed in {elapsed:.2f}s")
        print(f"   Embedding dimension: {analysis['embedding_dim']}")
        print(f"   Device: {analysis['device']}")
        print(f"   Model type: {analysis['model_type']}")
        
        return True
    
    except Exception as e:
        print(f"❌ Image analysis failed: {str(e)}")
        return False


def test_image_processing():
    """Test image processing utilities"""
    print("\n" + "="*60)
    print("TEST 4: Image Processing Utilities")
    print("="*60)
    
    try:
        # Create test image
        image = create_demo_image()
        print(f"✅ Original image loaded: {image.size}")
        
        # Test image statistics
        stats = ImageProcessor.get_image_stats(image)
        print(f"✅ Image statistics extracted")
        print(f"   Size: {stats['size']}")
        print(f"   Mode: {stats['mode']}")
        print(f"   Channels: {stats['channels']}")
        
        # Test image resizing
        resized = ImageProcessor.resize_image(image, max_size=256)
        print(f"✅ Image resized from {image.size} to {resized.size}")
        
        # Test image to bytes conversion
        image_bytes = ImageProcessor.image_to_bytes(image)
        print(f"✅ Image converted to bytes: {len(image_bytes)} bytes")
        
        return True
    
    except Exception as e:
        print(f"❌ Image processing failed: {str(e)}")
        return False


def test_configuration():
    """Test configuration settings"""
    print("\n" + "="*60)
    print("TEST 5: Configuration Settings")
    print("="*60)
    
    try:
        print(f"✅ Configuration loaded")
        print(f"   App name: {settings.app_name}")
        print(f"   Version: {settings.app_version}")
        print(f"   Device: {settings.device}")
        print(f"   CLIP Model: {settings.clip_model_name}")
        print(f"   API Port: {settings.api_port}")
        print(f"   Streamlit Port: {settings.streamlit_port}")
        print(f"   Max Caption Length: {settings.max_caption_length}")
        print(f"   Max Upload Size: {settings.max_upload_size_mb}MB")
        
        return True
    
    except Exception as e:
        print(f"❌ Configuration loading failed: {str(e)}")
        return False


def main():
    """Run all tests"""
    print("\n")
    print("╔" + "="*58 + "╗")
    print("║" + " "*58 + "║")
    print("║" + "  Image Captioning Application - Demo & Test Suite  ".center(58) + "║")
    print("║" + " "*58 + "║")
    print("╚" + "="*58 + "╝")
    
    results = {}
    
    # Test 1: Configuration
    results["Configuration"] = test_configuration()
    
    # Test 2: Model Loading
    captioner = test_model_loading()
    results["Model Loading"] = captioner is not None
    
    if captioner is None:
        print("\n❌ Cannot proceed without models")
        return
    
    # Test 3: Image Processing
    results["Image Processing"] = test_image_processing()
    
    # Test 4: Image Captioning
    results["Image Captioning"] = test_image_captioning(captioner)
    
    # Test 5: Image Analysis
    results["Image Analysis"] = test_image_analysis(captioner)
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    print(f"\nResults: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Application is working correctly.")
        print("\nNext steps:")
        print("  1. Start backend API: python backend/main.py")
        print("  2. Start frontend UI: streamlit run frontend/app.py")
        print("  3. Open http://localhost:8501 in your browser")
    else:
        print("\n⚠️  Some tests failed. Please check the errors above.")
        print("Try the following:")
        print("  1. Check that all dependencies are installed")
        print("  2. Verify GPU/CUDA setup if available")
        print("  3. Check logs for detailed error messages")
    
    print("\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
    except Exception as e:
        print(f"\n\nFatal error: {str(e)}")
        import traceback
        traceback.print_exc()
