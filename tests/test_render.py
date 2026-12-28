import pytest

from pdf_extractor.render import render_page_png


def test_render_page_png(text_pdf, tmp_path):
    out = tmp_path / "page.png"
    render_page_png(text_pdf, out, page_number=1, dpi=100)
    assert out.is_file()
    assert out.stat().st_size > 0


def test_render_page_png_invalid_page(text_pdf, tmp_path):
    with pytest.raises(ValueError):
        render_page_png(text_pdf, tmp_path / "page.png", page_number=99)
