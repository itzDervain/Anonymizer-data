import pytest
from validation.file_recognizer import FileRecognizer
from core.exceptions import ValidationError

class TestFileRecognizer:

    def test_recognize_csv(self, tmp_path):
        path = tmp_path / "data.csv"
        path.write_text("name,age\nAlice,25", encoding="utf-8")

        result = FileRecognizer.recognize(path)

        assert result["format"] == "csv"
        assert result["extension"] == ".csv"
        assert result["is_supported"] is True

    def test_recognize_excel(self, tmp_path):
        path = tmp_path / "data.xlsx"
        path.write_bytes(b"test")

        result = FileRecognizer.recognize(path)

        assert result["format"] == "excel"

    def test_recognize_json(self, tmp_path):
        path = tmp_path / "data.json"
        path.write_text('{"name": "Alice"}', encoding="utf-8")

        result = FileRecognizer.recognize(path)

        assert result["format"] == "json"

    def test_unsupported_extension(self, tmp_path):
        path = tmp_path / "data.pdf"
        path.write_text("test")

        with pytest.raises(ValidationError):
            FileRecognizer.recognize(path)

    def test_missing_file(self, tmp_path):
        path = tmp_path / "missing.csv"

        with pytest.raises(ValidationError):
            FileRecognizer.recognize(path)

    def test_supported_extensions(self):
        extensions = FileRecognizer.get_supported_extensions()

        assert ".csv" in extensions
        assert ".xlsx" in extensions
        assert ".xls" in extensions
        assert ".json" in extensions