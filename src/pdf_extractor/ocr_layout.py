"""Side-by-side extraction: rebuild scanned PDF pages as HTML.

Each page is rendered to an image and its text is recognized with
Tesseract. The generated HTML shows the page image next to the recognized
text, so both can be copied: the text by selection, and the image through
the browser context menu (Save image / Copy image).
"""

import base64
import html
import io
import os
from pathlib import Path

import pymupdf

from .ocr import _detect_tesseract_cmd

CSS = """
body { font-family: Arial, sans-serif; background: #e5e7eb; margin: 20px; }
.page-title { text-align: center; color: #6b7280; font-size: 16px; margin: 18px 0 8px; }
.row { display: flex; gap: 20px; align-items: flex-start; background: #ffffff;
       padding: 16px; margin: 0 auto 28px auto; max-width: 1200px;
       box-shadow: 0 1px 5px rgba(0,0,0,.25); }
.col { flex: 1; min-width: 0; }
.image-col img { max-width: 100%; height: auto; display: block; }
.hint { color: #6b7280; font-size: 12px; margin: 6px 0; }
.recognized { white-space: pre-wrap; line-height: 1.9; font-size: 16px;
              user-select: text; }
"""


def _configure_tesseract(pytesseract) -> None:
    cmd = _detect_tesseract_cmd()
    if cmd:
        pytesseract.pytesseract.tesseract_cmd = cmd
        tessdata = Path(cmd).parent / "tessdata"
        if tessdata.is_dir():
            os.environ.setdefault("TESSDATA_PREFIX", str(tessdata))


def extract_ocr_layout_html(
    pdf_path: str | Path,
    output_html: str | Path,
    dpi: int = 150,
    lang: str = "ara+eng",
    pages: list[int] | None = None,
) -> Path:
    """Rebuild scanned PDF pages as HTML with image next to recognized text."""
    import pytesseract
    from PIL import Image

    _configure_tesseract(pytesseract)
    out = Path(output_html)
    out.parent.mkdir(parents=True, exist_ok=True)
    bodies = []
    with pymupdf.open(pdf_path) as doc:
        selected = pages if pages else list(range(1, doc.page_count + 1))
        for number in selected:
            page = doc[number - 1]
            pixmap = page.get_pixmap(dpi=dpi)
            png_bytes = pixmap.tobytes("png")
            image = Image.open(io.BytesIO(png_bytes))
            text = pytesseract.image_to_string(image, lang=lang).strip()
            scan = base64.b64encode(png_bytes).decode("ascii")
            bodies.append(
                f'<h2 class="page-title">Page {number}</h2>\n'
                '<div class="row">\n'
                '  <div class="col image-col">\n'
                f'    <img src="data:image/png;base64,{scan}">\n'
                '    <div class="hint">Image: right-click → Save image / Copy image</div>\n'
                "  </div>\n"
                '  <div class="col text-col" dir="auto">\n'
                '    <div class="hint">Text: select → Copy</div>\n'
                f'    <div class="recognized">{html.escape(text)}</div>\n'
                "  </div>\n"
                "</div>"
            )
    document = (
        "<!DOCTYPE html>\n<html><head><meta charset='utf-8'>"
        f"<style>{CSS}</style></head><body>\n" + "\n".join(bodies) + "\n</body></html>"
    )
    out.write_text(document, encoding="utf-8")
    return out
