"""Side-by-side HTML export: each embedded image next to its text.

Every image embedded in a page is placed next to the text lines that
overlap it vertically, so each figure appears beside its corresponding
text. Both can be copied: text by selection, images via the browser
context menu.
"""

import base64
import html
from pathlib import Path

import pymupdf

from .page_content import build_page_content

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


def extract_ocr_layout_html(
    pdf_path: str | Path,
    output_html: str | Path,
    dpi: int = 150,
    lang: str = "ara+eng",
    pages: list[int] | None = None,
) -> Path:
    """Rebuild PDF pages as HTML with images next to their corresponding text."""
    out = Path(output_html)
    out.parent.mkdir(parents=True, exist_ok=True)
    bodies = []
    with pymupdf.open(pdf_path) as doc:
        selected = pages if pages else list(range(1, doc.page_count + 1))
        for number in selected:
            content = build_page_content(doc, doc[number - 1], number, dpi=dpi, lang=lang)
            parts = [f'<h2 class="page-title">Page {number}</h2>']
            for item in content.items:
                encoded = base64.b64encode(item.image_bytes).decode("ascii")
                parts.append(
                    '<div class="row">\n'
                    '  <div class="col image-col">\n'
                    f'    <img src="data:image/{item.ext};base64,{encoded}">\n'
                    "  </div>\n"
                    '  <div class="col text-col" dir="auto">\n'
                    f'    <div class="recognized">{html.escape(item.text)}</div>\n'
                    "  </div>\n"
                    "</div>"
                )
            if content.trailing_text:
                parts.append(
                    '<div class="row"><div class="col text-col" dir="auto">'
                    f'<div class="recognized">{html.escape(content.trailing_text)}'
                    "</div></div></div>"
                )
            if not content.items and not content.trailing_text:
                parts.append('<div class="hint">No text or images found on this page</div>')
            bodies.append("\n".join(parts))
    document = (
        "<!DOCTYPE html>\n<html><head><meta charset='utf-8'>"
        f"<style>{CSS}</style></head><body>\n" + "\n".join(bodies) + "\n</body></html>"
    )
    out.write_text(document, encoding="utf-8")
    return out
