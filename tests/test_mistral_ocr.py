import base64
from types import SimpleNamespace

import pytest

from pdf_extractor.mistral_ocr import extract_with_mistral_ocr, save_mistral_ocr_output


class _FakeOCR:
    def process(self, **kwargs):
        image_data = "data:image/png;base64," + base64.b64encode(
            b"fake-image-bytes"
        ).decode("ascii")
        page = SimpleNamespace(
            index=0,
            markdown="# Title\n\nSome text\n\n![img-0.png](img-0.png)",
            images=[SimpleNamespace(id="img-0.png", image_base64=image_data)],
        )
        return SimpleNamespace(pages=[page])


class _FakeClient:
    ocr = _FakeOCR()


def test_extract_with_fake_client(text_pdf):
    pages = extract_with_mistral_ocr(text_pdf, client=_FakeClient())
    assert len(pages) == 1
    assert pages[0].index == 0
    assert "Title" in pages[0].markdown
    assert pages[0].images[0].id == "img-0.png"


def test_save_output_writes_markdown_and_images(text_pdf, tmp_path):
    pages = save_mistral_ocr_output(text_pdf, tmp_path, client=_FakeClient())

    assert (tmp_path / "page-001.md").is_file()
    saved_images = list(tmp_path.glob("page-001-img-0.*"))
    assert len(saved_images) == 1
    assert saved_images[0].read_bytes() == b"fake-image-bytes"
    assert pages[0].images[0].path.endswith(saved_images[0].name)


def test_missing_api_key_raises(text_pdf, monkeypatch):
    monkeypatch.delenv("MISTRAL_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="MISTRAL_API_KEY"):
        extract_with_mistral_ocr(text_pdf)
