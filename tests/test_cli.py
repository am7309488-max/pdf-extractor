import json

from typer.testing import CliRunner

from pdf_extractor.cli import app

runner = CliRunner()


def test_cli_text_to_stdout(text_pdf):
    result = runner.invoke(app, ["text", str(text_pdf)])
    assert result.exit_code == 0
    assert "Hello PDF Extractor" in result.output


def test_cli_text_json_file(text_pdf, tmp_path):
    out = tmp_path / "out.json"
    result = runner.invoke(
        app, ["text", str(text_pdf), "-o", str(out), "-f", "json"]
    )
    assert result.exit_code == 0
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data[0]["page"] == 1
    assert "Hello PDF Extractor" in data[0]["text"]


def test_cli_images(image_pdf, tmp_path):
    out = tmp_path / "images"
    result = runner.invoke(app, ["images", str(image_pdf), "-o", str(out)])
    assert result.exit_code == 0
    assert "Extracted 1 image(s)" in result.output
    assert len(list(out.iterdir())) == 1


def test_cli_info(text_pdf):
    result = runner.invoke(app, ["info", str(text_pdf)])
    assert result.exit_code == 0
    assert json.loads(result.output)["pages"] == 2


def test_cli_missing_file(tmp_path):
    result = runner.invoke(app, ["text", str(tmp_path / "nope.pdf")])
    assert result.exit_code != 0


def test_cli_layout(image_pdf, tmp_path):
    out = tmp_path / "layout.html"
    result = runner.invoke(app, ["layout", str(image_pdf), "-o", str(out)])
    assert result.exit_code == 0
    assert out.is_file()
    assert "data:image" in out.read_text(encoding="utf-8")
