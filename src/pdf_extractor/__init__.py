"""pdf-extractor: extract text and images from PDF files."""

from .extractor import extract_text
from .images import extract_images
from .models import ExtractedImage, PageText

__version__ = "0.1.0"

__all__ = [
    "extract_text",
    "extract_images",
    "PageText",
    "ExtractedImage",
    "__version__",
]
