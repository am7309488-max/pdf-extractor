"""Render PDF pages to PNG images, exactly as they look in the original."""

from pathlib import Path

import pymupdf


def render_page_png(
    pdf_path: str | Path, output_png: str | Path, page_number: int = 1, dpi: int = 200
) -> Path:
    """Render one page of a PDF to a PNG image at the given DPI."""
    out = Path(output_png)
    out.parent.mkdir(parents=True, exist_ok=True)
    with pymupdf.open(pdf_path) as doc:
        if not 1 <= page_number <= doc.page_count:
            raise ValueError(f"Page {page_number} out of range (1..{doc.page_count})")
        pixmap = doc[page_number - 1].get_pixmap(dpi=dpi)
        pixmap.save(out)
    return out
