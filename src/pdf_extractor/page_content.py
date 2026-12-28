"""Shared page content building for the HTML and Word exporters.

Each page is rendered and its text recognized with Tesseract (with word
positions). Embedded images are extracted and paired with the text lines
that overlap them vertically, so every image appears next to its
corresponding text.
"""

import io
import os
from dataclasses import dataclass, field
from pathlib import Path

import pymupdf

from .ocr import _detect_tesseract_cmd

_SAFE_EXTENSIONS = {"png", "jpeg", "jpg"}
_PAIR_MARGIN = 12  # PDF points


@dataclass
class PageItem:
    image_bytes: bytes
    ext: str
    text: str


@dataclass
class PageContent:
    number: int
    items: list[PageItem] = field(default_factory=list)
    trailing_text: str = ""


def configure_tesseract(pytesseract) -> None:
    cmd = _detect_tesseract_cmd()
    if cmd:
        pytesseract.pytesseract.tesseract_cmd = cmd
        tessdata = Path(cmd).parent / "tessdata"
        if tessdata.is_dir():
            os.environ.setdefault("TESSDATA_PREFIX", str(tessdata))


def _ocr_lines(pytesseract, image, lang: str, scale: float) -> list[dict]:
    data = pytesseract.image_to_data(
        image, lang=lang, output_type=pytesseract.Output.DICT
    )
    groups: dict[tuple, list[int]] = {}
    for i, word in enumerate(data["text"]):
        if not word.strip():
            continue
        key = (data["block_num"][i], data["par_num"][i], data["line_num"][i])
        groups.setdefault(key, []).append(i)
    lines = []
    for idxs in groups.values():
        lines.append(
            {
                "top": min(data["top"][i] for i in idxs) * scale,
                "bottom": max(
                    data["top"][i] + data["height"][i] for i in idxs
                )
                * scale,
                "text": " ".join(data["text"][i] for i in idxs),
            }
        )
    lines.sort(key=lambda line: line["top"])
    return lines


def _extract_images(doc: pymupdf.Document, page: pymupdf.Page) -> list[dict]:
    images = []
    seen = set()
    for info in page.get_image_info(xrefs=True):
        xref = info["xref"]
        if not xref or xref in seen:
            continue
        seen.add(xref)
        try:
            base = doc.extract_image(xref)
            data = base["image"]
            ext = base["ext"].lower()
            if ext not in _SAFE_EXTENSIONS:
                from PIL import Image

                buffer = io.BytesIO()
                Image.open(io.BytesIO(data)).save(buffer, format="PNG")
                data = buffer.getvalue()
                ext = "png"
            if ext == "jpg":
                ext = "jpeg"
            images.append({"bytes": data, "ext": ext, "bbox": info["bbox"]})
        except Exception:
            continue
    return images


def build_page_content(
    doc: pymupdf.Document,
    page: pymupdf.Page,
    page_number: int,
    dpi: int = 150,
    lang: str = "ara+eng",
) -> PageContent:
    """Build the paired image/text content of one PDF page."""
    import pytesseract
    from PIL import Image

    configure_tesseract(pytesseract)
    pixmap = page.get_pixmap(dpi=dpi)
    image = Image.open(io.BytesIO(pixmap.tobytes("png")))
    lines = _ocr_lines(pytesseract, image, lang, scale=72 / dpi)
    images = _extract_images(doc, page)

    used: set[int] = set()
    items = []
    for img in images:
        _, iy0, _, iy1 = img["bbox"]
        paired = []
        for idx, line in enumerate(lines):
            if idx in used:
                continue
            if line["bottom"] >= iy0 - _PAIR_MARGIN and line["top"] <= iy1 + _PAIR_MARGIN:
                paired.append(line)
                used.add(idx)
        items.append(
            PageItem(
                image_bytes=img["bytes"],
                ext=img["ext"],
                text="\n".join(line["text"] for line in paired),
            )
        )
    trailing = "\n".join(
        line["text"] for idx, line in enumerate(lines) if idx not in used
    )
    return PageContent(number=page_number, items=items, trailing_text=trailing)
