from datetime import datetime, timezone
from typing import Any
from core.exceptions import SessionError

class SessionMetadata:

    @staticmethod
    def create(
        session_id: str,
        status: str = "active",
    ) -> dict[str, Any]:

        if not session_id:
            raise SessionError(
                "Session identifier is required."
            )

        return {
            "session_id": session_id,
            "created_at": datetime.now(
                timezone.utc
            ).isoformat(),
            "updated_at": datetime.now(
                timezone.utc
            ).isoformat(),
            "status": status,
            "files": [],
            "file_count": 0,
        }

    @staticmethod
    def update(
        metadata: dict,
        **updates,
    ) -> dict:

        if not isinstance(metadata, dict):
            raise SessionError(
                "Invalid session metadata."
            )

        protected_fields = {
            "session_id",
            "created_at",
        }

        if protected_fields.intersection(updates):
            raise SessionError(
                "Protected metadata fields cannot be modified."
            )

        result = metadata.copy()
        result.update(updates)

        result["updated_at"] = datetime.now(
            timezone.utc
        ).isoformat()

        result["file_count"] = len(
            result.get("files", [])
        )

        return result

    @staticmethod
    def add_file(
        metadata: dict,
        file_metadata: dict,
    ) -> dict:

        if not isinstance(metadata, dict):
            raise SessionError(
                "Invalid session metadata."
            )

        if not isinstance(file_metadata, dict):
            raise SessionError(
                "Invalid file metadata."
            )

        result = metadata.copy()
        result["files"] = list(
            result.get("files", [])
        )

        file_id = file_metadata.get("file_id")
        if not file_id:
            raise SessionError(
                "File identifier is required."
            )

        if any(
            item.get("file_id") == file_id
            for item in result["files"]
        ):
            raise SessionError(
                "File already registered."
            )

        result["files"].append(file_metadata.copy())
        return SessionMetadata.update(result)