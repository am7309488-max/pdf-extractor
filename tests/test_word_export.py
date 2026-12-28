import zipfile

import pytesseract
from docx import Document

from pdf_extractor.word_export import extract_word_docx


def _fake_data():
    return {
        "text": ["Hello", "PDF"],
        "left": [10, 60],
        "top": [150, 150],
        "width": [40, 40],
        "height": [14, 14],
        "block_num": [1, 1],
        "par_num": [1, 1],
        "line_num": [1, 1],
        "conf": [95, 95],
    }


def test_word_docx_with_embedded_image(image_pdf, tmp_path, monkeypatch):
    monkeypatch.setattr(pytesseract, "image_to_data", lambda *a, **k: _fake_data())

    out = tmp_path / "out.docx"
    extract_word_docx(image_pdf, out, dpi=72)

    assert out.is_file()
    document = Document(out)
    cell_texts = [
        cell.text for table in document.tables for row in table.rows for cell in row.cells
    ]
    assert any("Hello PDF" in text for text in cell_texts)
    with zipfile.ZipFile(out) as archive:
        media = [name for name in archive.namelist() if name.startswith("word/media/")]
    assert media


def test_word_docx_without_images(text_pdf, tmp_path, monkeypatch):
    monkeypatch.setattr(pytesseract, "image_to_data", lambda *a, **k: _fake_data())

    out = tmp_path / "out.docx"
    extract_word_docx(text_pdf, out, dpi=72)

    document = Document(out)
    paragraphs = "\n".join(paragraph.text for paragraph in document.paragraphs)
    assert "Hello PDF" in paragraphs
