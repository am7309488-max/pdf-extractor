import json
from dataclasses import asdict
from pathlib import Path

import pymupdf
import typer

from . import extractor
from . import images as images_module
from . import layout as layout_module
from . import mistral_ocr as mistral_module
from . import ocr as ocr_module
from . import ocr_layout as ocr_layout_module
from . import render as render_module
from . import word_export as word_module

app = typer.Typer(
    help="pdf-extractor: extract text and images from PDF files.",
    no_args_is_help=True,
)


def _check_pdf(pdf: Path) -> None:
    if not pdf.is_file():
        raise typer.BadParameter(f"File not found: {pdf}")


def _write_output(content: str, output: Path | None) -> None:
    if output is None:
        typer.echo(content, nl=False)
    else:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(content, encoding="utf-8")
        typer.echo(f"Saved to {output}")


@app.command()
def text(
    pdf: Path = typer.Argument(..., help="Path to the PDF file."),
    output: Path | None = typer.Option(
        None, "--output", "-o", help="Output file (default: stdout)."
    ),
    fmt: str = typer.Option(
        "txt", "--format", "-f", help="Output format: txt, md or json."
    ),
) -> None:
    """Extract the text of all pages."""
    _check_pdf(pdf)
    pages = extractor.extract_text(pdf)
    if fmt == "json":
        content = json.dumps(
            [asdict(page) for page in pages], ensure_ascii=False, indent=2
        ) + "\n"
    elif fmt == "md":
        content = extractor.pages_to_markdown(pages)
    elif fmt == "txt":
        content = extractor.pages_to_text(pages)
    else:
        raise typer.BadParameter(f"Unknown format: {fmt} (expected txt, md or json)")
    _write_output(content, output)


@app.command()
def images(
    pdf: Path = typer.Argument(..., help="Path to the PDF file."),
    output_dir: Path = typer.Option(
        ..., "--output-dir", "-o", help="Directory that will receive the images."
    ),
) -> None:
    """Extract every embedded image of the PDF."""
    _check_pdf(pdf)
    results = images_module.extract_images(pdf, output_dir)
    if not results:
        typer.echo("No images found.")
        return
    typer.echo(
        json.dumps([asdict(item) for item in results], ensure_ascii=False, indent=2)
    )
    typer.echo(f"Extracted {len(results)} image(s) to {output_dir}")


@app.command()
def ocr(
    pdf: Path = typer.Argument(..., help="Path to the scanned PDF file."),
    output: Path | None = typer.Option(
        None, "--output", "-o", help="Output file (default: stdout)."
    ),
    lang: str = typer.Option(
        "eng", "--lang", "-l", help="Tesseract language code, e.g. eng or ara."
    ),
    dpi: int = typer.Option(
        300, "--dpi", help="Rendering DPI used before OCR."
    ),
) -> None:
    """Extract text from a scanned PDF using OCR (Tesseract)."""
    _check_pdf(pdf)
    try:
        pages = ocr_module.ocr_pdf(pdf, dpi=dpi, lang=lang)
    except ImportError as exc:
        raise typer.BadParameter(
            "OCR support is not installed. Install it with: "
            "pip install 'pdf-extractor[ocr]' and make sure the Tesseract "
            "binary is available."
        ) from exc
    except Exception as exc:
        typer.echo(f"OCR failed: {exc}", err=True)
        raise typer.Exit(code=1) from exc
    _write_output(extractor.pages_to_text(pages), output)


@app.command()
def info(pdf: Path = typer.Argument(..., help="Path to the PDF file.")) -> None:
    """Show PDF metadata and page count."""
    _check_pdf(pdf)

    with pymupdf.open(pdf) as doc:
        payload = {
            "pages": doc.page_count,
            "metadata": doc.metadata,
            "is_encrypted": doc.is_encrypted,
        }
    typer.echo(json.dumps(payload, ensure_ascii=False, indent=2, default=str))


@app.command()
def layout(
    pdf: Path = typer.Argument(..., help="Path to the PDF file."),
    output: Path = typer.Option(
        ..., "--output", "-o", help="Output HTML file."
    ),
    pages: str | None = typer.Option(
        None, "--pages", "-p", help="Comma-separated page numbers, e.g. 1,2 (default: all)."
    ),
) -> None:
    """Recreate pages as HTML with text and images in their original positions."""
    _check_pdf(pdf)
    page_list = None
    if pages:
        try:
            page_list = [int(item) for item in pages.split(",")]
        except ValueError as exc:
            raise typer.BadParameter(
                f"Invalid --pages value: {pages} (expected e.g. 1,2)"
            ) from exc
    result = layout_module.extract_layout_html(pdf, output, pages=page_list)
    typer.echo(f"Saved layout HTML to {result}")


@app.command()
def png(
    pdf: Path = typer.Argument(..., help="Path to the PDF file."),
    output: Path = typer.Option(..., "--output", "-o", help="Output PNG file."),
    page: int = typer.Option(1, "--page", "-p", help="Page number (default: 1)."),
    dpi: int = typer.Option(200, "--dpi", help="Rendering DPI (default: 200)."),
) -> None:
    """Render one PDF page to a PNG image, exactly as in the original."""
    _check_pdf(pdf)
    try:
        result = render_module.render_page_png(pdf, output, page_number=page, dpi=dpi)
    except ValueError as exc:
        raise typer.BadParameter(str(exc)) from exc
    typer.echo(f"Saved page image to {result}")


@app.command()
def mistral_ocr(
    pdf: Path = typer.Argument(..., help="Path to the PDF file."),
    output_dir: Path = typer.Option(
        ..., "--output-dir", "-o", help="Directory for Markdown pages and images."
    ),
) -> None:
    """Extract text and images with the Mistral OCR API (needs MISTRAL_API_KEY)."""
    _check_pdf(pdf)
    try:
        pages = mistral_module.save_mistral_ocr_output(pdf, output_dir)
    except RuntimeError as exc:
        raise typer.BadParameter(str(exc)) from exc
    typer.echo(f"Saved {len(pages)} page(s) to {output_dir}")


@app.command()
def ocr_layout(
    pdf: Path = typer.Argument(..., help="Path to the scanned PDF file."),
    output: Path = typer.Option(..., "--output", "-o", help="Output HTML file."),
    dpi: int = typer.Option(200, "--dpi", help="Rendering DPI (default: 200)."),
    lang: str = typer.Option("ara+eng", "--lang", "-l", help="Tesseract languages."),
) -> None:
    """Rebuild pages as HTML with embedded images next to recognized text."""
    _check_pdf(pdf)
    try:
        result = ocr_layout_module.extract_ocr_layout_html(pdf, output, dpi=dpi, lang=lang)
    except Exception as exc:
        typer.echo(f"OCR layout failed: {exc}", err=True)
        raise typer.Exit(code=1) from exc
    typer.echo(f"Saved OCR layout HTML to {result}")


@app.command()
def word(
    pdf: Path = typer.Argument(..., help="Path to the PDF file."),
    output: Path = typer.Option(..., "--output", "-o", help="Output Word .docx file."),
    dpi: int = typer.Option(150, "--dpi", help="Rendering DPI (default: 150)."),
    lang: str = typer.Option("ara+eng", "--lang", "-l", help="Tesseract languages."),
) -> None:
    """Export pages to Word with embedded images next to their text."""
    _check_pdf(pdf)
    try:
        result = word_module.extract_word_docx(pdf, output, dpi=dpi, lang=lang)
    except Exception as exc:
        typer.echo(f"Word export failed: {exc}", err=True)
        raise typer.Exit(code=1) from exc
    typer.echo(f"Saved Word document to {result}")


if __name__ == "__main__":
    app()
