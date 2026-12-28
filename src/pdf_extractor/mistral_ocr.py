"""Text and image extraction through the Mistral OCR API.

Requires the optional ``mistral`` dependencies and a Mistral API key in the
``MISTRAL_API_KEY`` environment variable.
"""

import base64
import os
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class OCRImage:
    id: str
    data_base64: str | None = None
    path: str = ""


@dataclass
class OCRPage:
    index: int
    markdown: str
    images: list[OCRImage] = field(default_factory=list)


def _create_client(api_key: str | None = None):
    try:
        from mistralai.client import Mistral
    except ImportError as exc:
        raise RuntimeError(
            "Mistral OCR support is not installed. Install it with: "
            "pip install 'pdf-extractor[mistral]'"
        ) from exc
    key = api_key or os.environ.get("MISTRAL_API_KEY")
    if not key:
        raise RuntimeError(
            "Mistral API key not found. Create one at https://console.mistral.ai "
            "and set the MISTRAL_API_KEY environment variable."
        )
    return Mistral(api_key=key)


def extract_with_mistral_ocr(pdf_path, client=None) -> list[OCRPage]:
    """Extract Markdown text and images from a PDF using the Mistral OCR API."""
    if client is None:
        client = _create_client()
    data = base64.b64encode(Path(pdf_path).read_bytes()).decode("ascii")
    response = client.ocr.process(
        model="mistral-ocr-latest",
        document={
            "type": "document_url",
            "document_url": f"data:application/pdf;base64,{data}",
        },
        include_image_base64=True,
    )
    return [
        OCRPage(
            index=page.index,
            markdown=page.markdown,
            images=[
                OCRImage(id=image.id, data_base64=image.image_base64)
                for image in (page.images or [])
            ],
        )
        for page in response.pages
    ]


def save_mistral_ocr_output(pdf_path, output_dir, client=None) -> list[OCRPage]:
    """Run Mistral OCR and save Markdown pages and images into output_dir."""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    pages = extract_with_mistral_ocr(pdf_path, client=client)
    for page in pages:
        (out / f"page-{page.index + 1:03d}.md").write_text(
            page.markdown, encoding="utf-8"
        )
        for image in page.images:
            if not image.data_base64:
                continue
            header, payload = image.data_base64.split(",", 1)
            extension = header.split(";")[0].split("/")[-1]
            file_name = f"page-{page.index + 1:03d}-{Path(image.id).stem}.{extension}"
            (out / file_name).write_bytes(base64.b64decode(payload))
            image.path = str(out / file_name)
    return pages
