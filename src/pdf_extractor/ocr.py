import io
from pathlib import Path

import pymupdf

from .models import PageText


def ocr_pdf(pdf_path: str | Path, dpi: int = 300, lang: str = "eng") -> list[PageText]:
    """Run OCR on every page of a scanned PDF.

    Requires the optional ``ocr`` dependencies and the Tesseract binary.
    """
    import pytesseract
    from PIL import Image

    pages: list[PageText] = []
    with pymupdf.open(pdf_path) as doc:
        for index, page in enumerate(doc):
            pixmap = page.get_pixmap(dpi=dpi)
            image = Image.open(io.BytesIO(pixmap.tobytes("png")))
            text = pytesseract.image_to_string(image, lang=lang)
            pages.append(PageText(page=index + 1, text=text.strip()))
    return pages
