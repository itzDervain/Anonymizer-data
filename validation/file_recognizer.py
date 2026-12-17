from pathlib import Path
from core.exceptions import ValidationError

class FileRecognizer:
    SUPPORTED_FORMATS = {
        ".csv": "csv",
        ".xlsx": "excel",
        ".xls": "excel",
        ".json": "json",
    }

    MIME_TYPES = {
        "csv": "text/csv",
        "excel": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        "json": "application/json",
    }

    @classmethod
    def recognize(cls, file_path: str | Path) -> dict:
        path = Path(file_path)
        if not path.exists():
            raise ValidationError(
                f"File not found: {path}"
            )

        if not path.is_file():
            raise ValidationError(
                "The provided path is not a file."
            )

        extension = path.suffix.lower()
        if extension not in cls.SUPPORTED_FORMATS:
            raise ValidationError(
                f"Unsupported file format: {extension}"
            )

        file_format = cls.SUPPORTED_FORMATS[extension]

        return {
            "filename": path.name,
            "extension": extension,
            "format": file_format,
            "mime_type": cls.MIME_TYPES[file_format],
            "size_bytes": path.stat().st_size,
            "is_supported": True,
        }

    @classmethod
    def is_supported(cls, file_path: str | Path) -> bool:
        path = Path(file_path)

        return (
            path.is_file()
            and path.suffix.lower() in cls.SUPPORTED_FORMATS
        )

    @classmethod
    def get_supported_extensions(cls) -> list[str]:
        return list(cls.SUPPORTED_FORMATS.keys())