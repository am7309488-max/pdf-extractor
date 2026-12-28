"""Layout-preserving extraction: rebuild PDF pages as HTML.

Text lines and images are placed at their original coordinates, so the
output looks like the source page while keeping selectable text.
"""

import base64
import html
import unicodedata
from pathlib import Path

import pymupdf

SCALE = 96 / 72  # PDF points to CSS pixels

CSS = """
body { font-family: Arial, 'Segoe UI', sans-serif; background: #e5e7eb; margin: 20px; }
.page { position: relative; background: #ffffff; margin: 0 auto 28px auto;
        box-shadow: 0 1px 5px rgba(0, 0, 0, 0.25); overflow: hidden; }
.page-title { text-align: center; color: #6b7280; font-size: 14px; margin: 18px 0 8px; }
.line { line-height: 1.25; }
"""


def _is_rtl_char(char: str) -> bool:
    return unicodedata.name(char, "").startswith("ARABIC")


def _needs_rtl_fix(text: str) -> bool:
    """Detect Arabic presentation forms, a sign of visually-ordered text."""
    return any(
        _is_rtl_char(char) and unicodedata.decomposition(char).startswith("<")
        for char in text
    )


def _reverse_visual_runs(text: str) -> str:
    """Convert a visually-ordered RTL line back to logical order.

    Reverses the order of Arabic/non-Arabic runs and the characters inside
    Arabic runs, while keeping digits and Latin text untouched.
    """
    runs: list[list] = []
    for char in text:
        rtl = _is_rtl_char(char)
        if runs and runs[-1][0] == rtl:
            runs[-1][1] += char
        else:
            runs.append([rtl, char])
    fixed = []
    for rtl, run in reversed(runs):
        fixed.append(run[::-1] if rtl else run)
    return "".join(fixed)


def fix_rtl_text(text: str) -> str:
    """Best-effort conversion of visual-order Arabic text to logical order."""
    if not _needs_rtl_fix(text):
        return text
    return _reverse_visual_runs(unicodedata.normalize("NFKC", text))


def _color_to_hex(color: int) -> str:
    return f"#{color:06x}"


def _image_block_html(doc: pymupdf.Document, block: dict) -> str:
    image_bytes = block.get("image")
    ext = block.get("ext", "png")
    if image_bytes is None:
        base = doc.extract_image(block["xref"])
        image_bytes = base["image"]
        ext = base["ext"]
    data = base64.b64encode(image_bytes).decode("ascii")
    x0, y0, x1, y1 = block["bbox"]
    return (
        f'<img src="data:image/{ext};base64,{data}" '
        f'style="position:absolute;left:{x0 * SCALE:.1f}px;top:{y0 * SCALE:.1f}px;'
        f'width:{(x1 - x0) * SCALE:.1f}px;height:{(y1 - y0) * SCALE:.1f}px">'
    )


def _text_block_html(block: dict) -> list[str]:
    parts = []
    for line in block["lines"]:
        spans = []
        max_size = 0.0
        for span in line["spans"]:
            text = html.escape(span["text"])
            if not text:
                continue
            size = span["size"]
            max_size = max(max_size, size)
            weight = "bold" if span["flags"] & 16 else "normal"
            style = (
                f"font-size:{size * SCALE:.1f}px;"
                f"color:{_color_to_hex(span['color'])};font-weight:{weight}"
            )
            spans.append(f'<span style="{style}">{text}</span>')
        line_text = "".join(span["text"] for span in line["spans"])
        if spans and _needs_rtl_fix(line_text):
            first = next(
                (s for s in line["spans"] if s["text"].strip()), line["spans"][0]
            )
            size = max(s["size"] for s in line["spans"])
            weight = "bold" if any(s["flags"] & 16 for s in line["spans"]) else "normal"
            style = (
                f"font-size:{size * SCALE:.1f}px;"
                f"color:{_color_to_hex(first['color'])};font-weight:{weight}"
            )
            fixed = html.escape(fix_rtl_text(line_text))
            spans = [f'<span style="{style}">{fixed}</span>']
        if not spans:
            continue
        x0, y0, _, _ = line["bbox"]
        parts.append(
            f'<div class="line" dir="auto" '
            f'style="position:absolute;left:{x0 * SCALE:.1f}px;top:{y0 * SCALE:.1f}px;'
            f'font-size:{max_size * SCALE:.1f}px;white-space:nowrap">'
            + "".join(spans)
            + "</div>"
        )
    return parts


def _page_to_html(doc: pymupdf.Document, page: pymupdf.Page) -> str:
    width = page.rect.width * SCALE
    height = page.rect.height * SCALE
    parts = [f'<div class="page" style="width:{width:.0f}px;height:{height:.0f}px">']
    for block in page.get_text("dict")["blocks"]:
        if block["type"] == 1:
            parts.append(_image_block_html(doc, block))
        elif block["type"] == 0:
            parts.extend(_text_block_html(block))
    parts.append("</div>")
    return "\n".join(parts)


def extract_layout_html(
    pdf_path: str | Path, output_html: str | Path, pages: list[int] | None = None
) -> Path:
    """Rebuild the selected pages of a PDF as a self-contained HTML file.

    Text and images keep their original positions on each page.
    """
    out = Path(output_html)
    out.parent.mkdir(parents=True, exist_ok=True)
    bodies = []
    with pymupdf.open(pdf_path) as doc:
        selected = pages if pages else list(range(1, doc.page_count + 1))
        for number in selected:
            page = doc[number - 1]
            bodies.append(f'<h2 class="page-title">Page {number}</h2>')
            bodies.append(_page_to_html(doc, page))
    document = (
        "<!DOCTYPE html>\n<html><head><meta charset='utf-8'>"
        f"<style>{CSS}</style></head><body>\n" + "\n".join(bodies) + "\n</body></html>"
    )
    out.write_text(document, encoding="utf-8")
    return out
