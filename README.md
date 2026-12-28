# pdf-extractor

Professional PDF text and image extraction toolkit for Python — as a **library** and a **CLI**, with optional **OCR** for scanned documents.

## Features

- **Text extraction** page by page, output as `txt`, `md` or `json`
- **Image extraction** — every embedded image saved with its metadata (page, dimensions, format, size)
- **OCR** for scanned PDFs via Tesseract (multi-language, e.g. `eng`, `ara`)
- **PDF info** — page count and metadata
- **Layout HTML** — rebuild pages with text and images in their original positions (open in any browser), with automatic Arabic direction fixing
- **Page PNG** — save any page as a high-quality image, an exact copy of the original
- **Mistral OCR** — AI-powered extraction with clean Markdown and images (optional, needs a free API key)
- **Text + Image HTML** — rebuild pages as HTML with each embedded image (figure) next to its corresponding text, so both can be copied (free and offline)
- **Word (.docx)** — export pages to Word with each image in a table cell beside its corresponding text (install with `pip install "pdf-extractor[word]"`)
- Type hints, pytest test suite, Ruff linting, Dockerfile and GitHub Actions CI

## Installation

```bash
pip install pdf-extractor          # core
pip install "pdf-extractor[ocr]"   # with OCR support
```

## CLI usage

```bash
# Extract text to stdout
pdf-extractor text document.pdf

# Extract text to a Markdown file
pdf-extractor text document.pdf -o out.md -f md

# Extract all embedded images with metadata
pdf-extractor images document.pdf -o ./images

# OCR a scanned PDF (Arabic + English)
pdf-extractor ocr scanned.pdf -l ara+eng -o out.txt

# Show PDF metadata and page count
pdf-extractor info document.pdf

# Recreate pages as HTML: text and images in their original positions
pdf-extractor layout document.pdf -o layout.html
pdf-extractor layout document.pdf -o layout.html -p 1,2   # selected pages only

# Save a page as a PNG image (exact copy of the original)
pdf-extractor png document.pdf -o page.png -p 1 --dpi 200

# Rebuild pages as HTML with each image next to its corresponding text
pdf-extractor ocr-layout scanned.pdf -o ocr_layout.html -l ara+eng

# Export pages to Word with images next to their corresponding text
pdf-extractor word document.pdf -o output.docx -l ara+eng
```

> OCR requires the [Tesseract](https://github.com/tesseract-ocr/tesseract) binary installed on your system.

## Graphical interface (GUI)

An elegant Tkinter interface is included in `gui.py` (no extra dependencies):

```bash
python gui.py
```

You can also open `gui.py` in **IDLE** and press **F5** to run it.

The GUI provides: **PDF Info**, **Extract Text**, **Extract Images**, **Layout HTML**
(text + images in original positions), **Save Page PNG** (exact page image),
**Mistral OCR (AI)**, **OCR (Tesseract, free)** for offline Arabic OCR, and
**Text + Image HTML** and **Word (.docx)**: each embedded image next to its
corresponding text, both copyable.

## Mistral OCR (AI extraction)

For best results on complex layouts and Arabic text, use the Mistral OCR API.
The PDF is sent to Mistral servers for processing.

```bash
pip install "pdf-extractor[mistral]"
```

Create a free API key at [console.mistral.ai](https://console.mistral.ai) and set it:

```bash
# Windows CMD
set MISTRAL_API_KEY=your_key_here
# Linux / macOS
 export MISTRAL_API_KEY=your_key_here
```

Then run:

```bash
pdf-extractor mistral-ocr document.pdf -o ./ocr_output
```

This saves one Markdown file per page plus the extracted images. The GUI also has a **Mistral OCR (AI)** button.

## Library usage

```python
from pdf_extractor import extract_text, extract_images

pages = extract_text("document.pdf")
for page in pages:
    print(page.page, page.text)

items = extract_images("document.pdf", "images")
for item in items:
    print(item.page, item.width, item.height, item.path)
```

## Development

```bash
pip install -e ".[dev]"
pytest          # run the test suite
ruff check .    # lint
```

## Docker

```bash
docker build -t pdf-extractor .
docker run --rm -v "$PWD:/data" pdf-extractor text /data/document.pdf
```

## License

MIT — see [LICENSE](LICENSE).
