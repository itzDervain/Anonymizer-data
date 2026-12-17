from datetime import datetime
from core.exceptions import SessionError

class SessionValidator:
    ALLOWED_STATUSES = {
        "active",
        "closed",
    }
    REQUIRED_FIELDS = {
        "session_id",
        "created_at",
        "status",
        "files",
    }

    @classmethod
    def validate_metadata(cls, metadata: dict) -> bool:
        if not isinstance(metadata, dict):
            raise SessionError(
                "Session metadata must be a dictionary."
            )

        missing = cls.REQUIRED_FIELDS - metadata.keys()
        if missing:
            raise SessionError(
                f"Missing session fields: {sorted(missing)}"
            )

        cls.validate_status(metadata["status"])
        cls.validate_date(metadata["created_at"])
        cls.validate_files(metadata["files"])

        return True

    @classmethod
    def validate_status(cls, status: str) -> bool:
        if status not in cls.ALLOWED_STATUSES:
            raise SessionError(
                "Invalid session status."
            )

        return True

    @staticmethod
    def validate_date(date_value: str) -> bool:
        if not isinstance(date_value, str):
            raise SessionError(
                "Invalid session date."
            )

        try:
            datetime.fromisoformat(date_value)

        except ValueError as exc:
            raise SessionError(
                "Invalid session date format."
            ) from exc

        return True

    @staticmethod
    def validate_files(files: list) -> bool:
        if not isinstance(files, list):
            raise SessionError(
                "Session files must be a list."
            )

        identifiers = set()

        for file in files:

            if not isinstance(file, dict):
                raise SessionError(
                    "Invalid file metadata."
                )

            required = {
                "file_id",
                "filename",
                "format",
                "registered_at",
            }

            if not required.issubset(file):
                raise SessionError(
                    "Incomplete file metadata."
                )

            file_id = file["file_id"]

            if (
                not isinstance(file_id, str)
                or not file_id
                or file_id in identifiers
            ):
                raise SessionError(
                    "Invalid or duplicate file identifier."
                )

            identifiers.add(file_id)
        return True