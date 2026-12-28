from pathlib import Path

import pymupdf

from .models import ExtractedImage


def extract_images(pdf_path: str | Path, output_dir: str | Path) -> list[ExtractedImage]:
    """Extract every embedded image of a PDF into output_dir.

    Each image is saved once, deduplicated by its xref, together with
    its metadata (page, dimensions, format and size).
    """
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    saved: set[int] = set()
    results: list[ExtractedImage] = []

    with pymupdf.open(pdf_path) as doc:
        for index, page in enumerate(doc):
            for image_info in page.get_images(full=True):
                xref = image_info[0]
                if xref in saved:
                    continue
                base = doc.extract_image(xref)
                ext = base["ext"]
                data = base["image"]
                file_path = out / f"page-{index + 1:03d}-xref-{xref}.{ext}"
                file_path.write_bytes(data)
                saved.add(xref)
                results.append(
                    ExtractedImage(
                        page=index + 1,
                        xref=xref,
                        width=base["width"],
                        height=base["height"],
                        ext=ext,
                        path=str(file_path),
                        size_bytes=len(data),
                    )
                )
    return results
