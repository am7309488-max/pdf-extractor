import pymupdf
import pytest
from PIL import Image


@pytest.fixture
def text_pdf(tmp_path):
    doc = pymupdf.open()
    first = doc.new_page()
    first.insert_text((72, 72), "Hello PDF Extractor")
    second = doc.new_page()
    second.insert_text((72, 72), "Second page content")
    path = tmp_path / "sample_text.pdf"
    doc.save(path)
    doc.close()
    return path


@pytest.fixture
def image_pdf(tmp_path):
    image_path = tmp_path / "pixel.png"
    Image.new("RGB", (24, 24), color=(200, 30, 30)).save(image_path)

    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_text((72, 72), "Page with image")
    page.insert_image(pymupdf.Rect(72, 100, 192, 220), filename=str(image_path))
    path = tmp_path / "sample_image.pdf"
    doc.save(path)
    doc.close()
    return path
