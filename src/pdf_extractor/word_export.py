"""Word (.docx) export: each embedded image next to its corresponding text.

Uses the same page pairing as the HTML export: every image embedded in a
page is placed in a table cell beside the text lines that overlap it.
"""

import io
from pathlib import Path

import pymupdf

from .page_content import build_page_content


def extract_word_docx(
    pdf_path: str | Path,
    output_docx: str | Path,
    dpi: int = 150,
    lang: str = "ara+eng",
    pages: list[int] | None = None,
) -> Path:
    """Export PDF pages to a Word document with images next to their text."""
    from docx import Document
    from docx.shared import Inches

    out = Path(output_docx)
    out.parent.mkdir(parents=True, exist_ok=True)
    document = Document()
    with pymupdf.open(pdf_path) as doc:
        selected = pages if pages else list(range(1, doc.page_count + 1))
        for number in selected:
            content = build_page_content(doc, doc[number - 1], number, dpi=dpi, lang=lang)
            document.add_heading(f"Page {number}", level=2)
            if content.items:
                table = document.add_table(rows=len(content.items), cols=2)
                table.style = "Table Grid"
                for row, item in zip(table.rows, content.items, strict=False):
                    image_cell, text_cell = row.cells
                    image_cell.paragraphs[0].add_run().add_picture(
                        io.BytesIO(item.image_bytes), width=Inches(3)
                    )
                    text_cell.text = item.text
            if content.trailing_text:
                document.add_paragraph(content.trailing_text)
    document.save(out)
    return out
