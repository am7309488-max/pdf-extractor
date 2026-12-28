from pdf_extractor import extract_text
from pdf_extractor.extractor import pages_to_markdown, pages_to_text


def test_extract_text_returns_all_pages(text_pdf):
    pages = extract_text(text_pdf)
    assert [page.page for page in pages] == [1, 2]
    assert "Hello PDF Extractor" in pages[0].text
    assert "Second page content" in pages[1].text


def test_pages_to_text_has_page_headers(text_pdf):
    content = pages_to_text(extract_text(text_pdf))
    assert "===== Page 1 =====" in content
    assert "===== Page 2 =====" in content


def test_pages_to_markdown(text_pdf):
    content = pages_to_markdown(extract_text(text_pdf))
    assert "## Page 1" in content
    assert "Hello PDF Extractor" in content
