from pathlib import Path

import pymupdf

from .models import PageText


def extract_text(pdf_path: str | Path) -> list[PageText]:
    """Extract the text of every page of a PDF, page by page."""
    pages: list[PageText] = []
    with pymupdf.open(pdf_path) as doc:
        for index, page in enumerate(doc):
            pages.append(PageText(page=index + 1, text=page.get_text("text")))
    return pages


def pages_to_text(pages: list[PageText]) -> str:
    """Render extracted pages as plain text with page headers."""
    chunks = []
    for item in pages:
        chunks.append(f"===== Page {item.page} =====\n{item.text.strip()}")
    return "\n\n".join(chunks) + "\n"


def pages_to_markdown(pages: list[PageText]) -> str:
    """Render extracted pages as Markdown with one section per page."""
    chunks = []
    for item in pages:
        chunks.append(f"## Page {item.page}\n\n{item.text.strip()}")
    return "\n\n".join(chunks) + "\n"
