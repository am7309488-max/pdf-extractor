from pdf_extractor import ocr as ocr_module


def test_detect_tesseract_cmd_finds_default_path(monkeypatch):
    monkeypatch.setattr(
        ocr_module.os.path, "isfile", lambda path: path.endswith("tesseract.exe")
    )
    assert ocr_module._detect_tesseract_cmd() == r"C:\Program Files\Tesseract-OCR\tesseract.exe"


def test_detect_tesseract_cmd_not_found(monkeypatch):
    monkeypatch.setattr(ocr_module.os.path, "isfile", lambda path: False)
    assert ocr_module._detect_tesseract_cmd() is None
