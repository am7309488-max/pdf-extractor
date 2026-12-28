import pytesseract

from pdf_extractor.ocr_layout import extract_ocr_layout_html


def _fake_data():
    return {
        "text": ["Hello", "PDF", ""],
        "left": [10, 60, 0],
        "top": [10, 10, 0],
        "width": [40, 40, 0],
        "height": [14, 14, 0],
        "block_num": [1, 1, 1],
        "par_num": [1, 1, 1],
        "line_num": [1, 1, 1],
        "conf": [95, 95, -1],
    }


def test_ocr_layout_html(text_pdf, tmp_path, monkeypatch):
    monkeypatch.setattr(pytesseract, "image_to_data", lambda *a, **k: _fake_data())

    out = tmp_path / "ocr.html"
    extract_ocr_layout_html(text_pdf, out, dpi=72)

    content = out.read_text(encoding="utf-8")
    assert "Hello PDF" in content
    assert "data:image/png;base64" in content
    assert "ocr-line" in content
    assert "show-text" in content
