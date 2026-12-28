"""OCR-based layout extraction: rebuild scanned PDF pages as HTML.

Each page is rendered, its text is recognized with Tesseract (including word
positions), and the result is a self-contained HTML page showing the original
scan with a selectable text layer placed exactly like the original.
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
.toolbar { text-align: center; margin-bottom: 16px; }
.toolbar button { font-size: 14px; padding: 6px 14px; cursor: pointer; }
.page { position: relative; margin: 0 auto 28px auto; box-shadow: 0 1px 5px rgba(0,0,0,.25); }
.page img.scan { display: block; }
.ocr-line { position: absolute; color: transparent; white-space: nowrap; line-height: 1; }
body.show-text .ocr-line { color: #b91c1c; background: rgba(255,255,0,.25); }
.page-title { text-align: center; color: #6b7280; font-size: 14px; }
"""


def _configure_tesseract(pytesseract) -> None:
    cmd = _detect_tesseract_cmd()
    if cmd:
        pytesseract.pytesseract.tesseract_cmd = cmd
        tessdata = Path(cmd).parent / "tessdata"
        if tessdata.is_dir():
            os.environ.setdefault("TESSDATA_PREFIX", str(tessdata))


def _lines_from_data(data: dict) -> list[dict]:
    groups: dict[tuple, list[int]] = {}
    for i, word in enumerate(data["text"]):
        if not word.strip():
            continue
        key = (data["block_num"][i], data["par_num"][i], data["line_num"][i])
        groups.setdefault(key, []).append(i)
    lines = []
    for idxs in groups.values():
        left = min(data["left"][i] for i in idxs)
        top = min(data["top"][i] for i in idxs)
        right = max(data["left"][i] + data["width"][i] for i in idxs)
        bottom = max(data["top"][i] + data["height"][i] for i in idxs)
        lines.append(
            {
                "left": left,
                "top": top,
                "width": right - left,
                "height": bottom - top,
                "text": " ".join(data["text"][i] for i in idxs),
            }
        )
    lines.sort(key=lambda line: (line["top"], line["left"]))
    return lines


def extract_ocr_layout_html(
    pdf_path: str | Path,
    output_html: str | Path,
    dpi: int = 200,
    lang: str = "ara+eng",
    pages: list[int] | None = None,
) -> Path:
    """Rebuild scanned PDF pages as HTML using Tesseract OCR positions."""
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
            data = pytesseract.image_to_data(
                image, lang=lang, output_type=pytesseract.Output.DICT
            )
            scan = base64.b64encode(png_bytes).decode("ascii")
            parts = [
                f'<h2 class="page-title">Page {number}</h2>',
                f'<div class="page" style="width:{pixmap.width}px">',
                f'<img class="scan" src="data:image/png;base64,{scan}" '
                f'width="{pixmap.width}" height="{pixmap.height}">',
            ]
            for line in _lines_from_data(data):
                style = (
                    f"left:{line['left']}px;top:{line['top']}px;"
                    f"width:{line['width']}px;height:{line['height']}px;"
                    f"font-size:{line['height']}px"
                )
                parts.append(
                    f'<div class="ocr-line" dir="auto" style="{style}">'
                    f"{html.escape(line['text'])}</div>"
                )
            parts.append("</div>")
            bodies.append("\n".join(parts))
    toolbar = (
        '<div class="toolbar"><button '
        "onclick=\"document.body.classList.toggle('show-text')\">"
        "Show / hide recognized text</button> "
        "(select any text to copy it)</div>"
    )
    document = (
        "<!DOCTYPE html>\n<html><head><meta charset='utf-8'>"
        f"<style>{CSS}</style></head><body>\n{toolbar}\n"
        + "\n".join(bodies)
        + "\n</body></html>"
    )
    out.write_text(document, encoding="utf-8")
    return out
