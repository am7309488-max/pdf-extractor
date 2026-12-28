"""Side-by-side extraction: rebuild PDF pages as HTML.

The images embedded in each page (figures, diagrams, photos) are extracted
and shown next to the page's text recognized with Tesseract. The generated
HTML lets the user copy the text by selection and save/copy each image via
the browser context menu.
"""

import base64
import html
import io
import os
from pathlib import Path

import pymupdf

from .ocr import _detect_tesseract_cmd

_BROWSER_EXTENSIONS = {"png", "jpeg", "jpg", "gif", "bmp", "webp"}

CSS = """
body { font-family: Arial, sans-serif; background: #e5e7eb; margin: 20px; }
.page-title { text-align: center; color: #6b7280; font-size: 16px; margin: 18px 0 8px; }
.row { display: flex; gap: 20px; align-items: flex-start; background: #ffffff;
       padding: 16px; margin: 0 auto 28px auto; max-width: 1200px;
       box-shadow: 0 1px 5px rgba(0,0,0,.25); }
.col { flex: 1; min-width: 0; }
.image-col img { max-width: 100%; height: auto; display: block; margin-bottom: 8px; }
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


def _embedded_images(doc: pymupdf.Document, page: pymupdf.Page) -> list[str]:
    """Return data URIs of the images embedded in a page."""
    uris = []
    seen = set()
    for info in page.get_image_info(xrefs=True):
        xref = info["xref"]
        if not xref or xref in seen:
            continue
        seen.add(xref)
        base = doc.extract_image(xref)
        data = base["image"]
        ext = base["ext"].lower()
        if ext not in _BROWSER_EXTENSIONS:
            from PIL import Image

            buffer = io.BytesIO()
            Image.open(io.BytesIO(data)).save(buffer, format="PNG")
            data = buffer.getvalue()
            ext = "png"
        if ext == "jpg":
            ext = "jpeg"
        encoded = base64.b64encode(data).decode("ascii")
        uris.append(f"data:image/{ext};base64,{encoded}")
    return uris


def extract_ocr_layout_html(
    pdf_path: str | Path,
    output_html: str | Path,
    dpi: int = 150,
    lang: str = "ara+eng",
    pages: list[int] | None = None,
) -> Path:
    """Rebuild PDF pages as HTML with embedded images next to recognized text."""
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
            image = Image.open(io.BytesIO(pixmap.tobytes("png")))
            text = pytesseract.image_to_string(image, lang=lang).strip()
            uris = _embedded_images(doc, page)
            if uris:
                images_html = "\n".join(f'    <img src="{uri}">' for uri in uris)
            else:
                images_html = '    <div class="hint">No embedded images on this page</div>'
            bodies.append(
                f'<h2 class="page-title">Page {number}</h2>\n'
                '<div class="row">\n'
                '  <div class="col image-col">\n'
                f"{images_html}\n"
                '    <div class="hint">Images: right-click → Save image / Copy image</div>\n'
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
