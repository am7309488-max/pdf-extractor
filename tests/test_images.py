from pathlib import Path

from pdf_extractor import extract_images


def test_extract_images_saves_files(image_pdf, tmp_path):
    out = tmp_path / "images"
    results = extract_images(image_pdf, out)

    assert len(results) == 1
    item = results[0]
    assert item.page == 1
    assert item.width == 24
    assert item.height == 24
    assert item.size_bytes > 0

    saved = Path(item.path)
    assert saved.is_file()
    assert saved.parent == out
    assert len(list(out.iterdir())) == 1


def test_extract_images_from_pdf_without_images(text_pdf, tmp_path):
    results = extract_images(text_pdf, tmp_path / "images")
    assert results == []
