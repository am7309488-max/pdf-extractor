import pytesseract

from pdf_extractor.ocr_layout import extract_ocr_layout_html


def test_ocr_layout_html_side_by_side(text_pdf, tmp_path, monkeypatch):
    monkeypatch.setattr(pytesseract, "image_to_string", lambda *a, **k: "Hello PDF")

    out = tmp_path / "ocr.html"
    extract_ocr_layout_html(text_pdf, out, dpi=72)

    content = out.read_text(encoding="utf-8")
    assert "Hello PDF" in content
    assert "data:image/png;base64" in content
    assert "image-col" in content
    assert "text-col" in content
    assert "recognized" in content
