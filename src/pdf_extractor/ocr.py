"""OCR extraction through Tesseract (offline, free)."""

import io
import os
from pathlib import Path

import pymupdf

from .models import PageText

_WINDOWS_TESSERACT_PATHS = [
    r"C:\Program Files\Tesseract-OCR\tesseract.exe",
    r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
]


def _detect_tesseract_cmd() -> str | None:
    """Find the Tesseract executable on Windows without relying on PATH."""
    for candidate in _WINDOWS_TESSERACT_PATHS:
        if os.path.isfile(candidate):
            return candidate
    return None


def ocr_pdf(
    pdf_path: str | Path,
    dpi: int = 300,
    lang: str = "eng",
    tesseract_cmd: str | None = None,
) -> list[PageText]:
    """Run OCR on every page of a scanned PDF.

    Requires the optional ``ocr`` dependencies and the Tesseract binary.
    On Windows the executable is auto-detected in its default install
    location when ``tesseract_cmd`` is not given.
    """
    import pytesseract
    from PIL import Image

    cmd = tesseract_cmd or _detect_tesseract_cmd()
    if cmd:
        pytesseract.pytesseract.tesseract_cmd = cmd
        tessdata = Path(cmd).parent / "tessdata"
        if tessdata.is_dir():
            os.environ.setdefault("TESSDATA_PREFIX", str(tessdata))

    pages: list[PageText] = []
    with pymupdf.open(pdf_path) as doc:
        for index, page in enumerate(doc):
            pixmap = page.get_pixmap(dpi=dpi)
            image = Image.open(io.BytesIO(pixmap.tobytes("png")))
            text = pytesseract.image_to_string(image, lang=lang)
            pages.append(PageText(page=index + 1, text=text.strip()))
    return pages
