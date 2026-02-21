"""
Models package containing CLIP+GPT caption generation model.
"""

from .caption_model import CLIPGPTCaptioner, load_captioner

__all__ = ["CLIPGPTCaptioner", "load_captioner"]
