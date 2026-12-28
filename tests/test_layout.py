import unicodedata

from pdf_extractor.layout import (
    _needs_rtl_fix,
    _reverse_visual_runs,
    extract_layout_html,
    fix_rtl_text,
)


def test_layout_html_contains_text_and_image(image_pdf, tmp_path):
    out = tmp_path / "layout.html"
    extract_layout_html(image_pdf, out)

    content = out.read_text(encoding="utf-8")
    assert "Page with image" in content
    assert "data:image" in content
    assert "position:absolute" in content


def test_layout_html_all_pages(text_pdf, tmp_path):
    out = tmp_path / "layout.html"
    extract_layout_html(text_pdf, out)

    content = out.read_text(encoding="utf-8")
    assert "Page 1" in content
    assert "Page 2" in content
    assert "Hello PDF Extractor" in content
    assert "Second page content" in content


def test_layout_html_selected_pages(text_pdf, tmp_path):
    out = tmp_path / "layout.html"
    extract_layout_html(text_pdf, out, pages=[2])

    content = out.read_text(encoding="utf-8")
    assert "Page 2" in content
    assert "Second page content" in content
    assert "Hello PDF Extractor" not in content


def test_reverse_visual_runs_restores_logical_order():
    assert _reverse_visual_runs(" 5لاؤسلا") == "السؤال 5"


def test_needs_rtl_fix_detects_presentation_forms():
    assert _needs_rtl_fix(chr(0xFE8E))
    assert not _needs_rtl_fix("Hello 2023")


def test_fix_rtl_text_normalizes_presentation_forms():
    char = chr(0xFE8E)
    assert fix_rtl_text(char) == unicodedata.normalize("NFKC", char)
    assert fix_rtl_text("Plain text") == "Plain text"
