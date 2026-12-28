from pdf_extractor.layout import extract_layout_html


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
