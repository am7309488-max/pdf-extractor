import pytesseract

from pdf_extractor.ocr_layout import extract_ocr_layout_html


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


def test_html_with_embedded_image(image_pdf, tmp_path, monkeypatch):
    monkeypatch.setattr(pytesseract, "image_to_data", lambda *a, **k: _fake_data())

    out = tmp_path / "ocr.html"
    extract_ocr_layout_html(image_pdf, out, dpi=72)

    content = out.read_text(encoding="utf-8")
    assert "data:image/png;base64" in content
    assert "Hello PDF" in content
    assert "image-col" in content
    assert "text-col" in content


def test_html_without_images(text_pdf, tmp_path, monkeypatch):
    monkeypatch.setattr(pytesseract, "image_to_data", lambda *a, **k: _fake_data())

    out = tmp_path / "ocr.html"
    extract_ocr_layout_html(text_pdf, out, dpi=72)

    content = out.read_text(encoding="utf-8")
    assert "Hello PDF" in content
    assert "data:image" not in content
