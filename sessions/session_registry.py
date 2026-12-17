import json
import threading
from pathlib import Path
from typing import Any
from core.config import settings
from core.exceptions import SessionError
from security.access_control import AccessControl

class SessionRegistry:
    REGISTRY_FILENAME = "session_registry.json"
    NOT_FOUND_ERROR = "Session not found."

    def __init__(self, storage_dir: Path | None = None):
        self.storage_dir = (
            Path(storage_dir)
            if storage_dir is not None
            else Path(settings.sessions_dir)
        )

        self.storage_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        self.registry_path = (
            self.storage_dir / self.REGISTRY_FILENAME
        )

        self._lock = threading.RLock()
        if not self.registry_path.exists():
            self._write({})

    def _read(self) -> dict:
        try:
            if not self.registry_path.exists():
                return {}

            with open(
                self.registry_path,
                "r",
                encoding="utf-8"
            ) as file:

                data = json.load(file)

            if not isinstance(data, dict):
                raise SessionError(
                    "Invalid session registry structure."
                )

            return data

        except SessionError:
            raise

        except Exception as exc:
            raise SessionError(
                "Unable to read session registry."
            ) from exc

    def _write(self, data: dict) -> None:
        temporary_path = self.registry_path.with_suffix(".tmp")

        try:
            with open(
                temporary_path,
                "w",
                encoding="utf-8"
            ) as file:

                json.dump(
                    data,
                    file,
                    ensure_ascii=False,
                    indent=4,
                )

                file.flush()

            temporary_path.replace(self.registry_path)

        except Exception as exc:

            if temporary_path.exists():
                temporary_path.unlink()

            raise SessionError(
                "Unable to save session registry."
            ) from exc

    def register(self, metadata: dict) -> None:
        if not isinstance(metadata, dict):
            raise SessionError(
                "Invalid session metadata."
            )
        session_id = metadata.get("session_id")

        AccessControl.validate_session_id(session_id)

        with self._lock:
            registry = self._read()

            if session_id in registry:
                raise SessionError(
                    "Session already exists."
                )

            registry[session_id] = metadata.copy()
            self._write(registry)

    def get(self, session_id: str) -> dict:
        AccessControl.validate_session_id(session_id)

        with self._lock:
            registry = self._read()

            if session_id not in registry:
                raise SessionError(self.NOT_FOUND_ERROR)

            return registry[session_id].copy()

    def add_file(
        self,
        session_id: str,
        file_metadata: dict[str, Any],
    ) -> None:

        AccessControl.validate_session_id(session_id)
        if not isinstance(file_metadata, dict):
            raise SessionError(
                "Invalid file metadata."
            )

        file_id = file_metadata.get("file_id")

        if not isinstance(file_id, str) or not file_id:
            raise SessionError(
                "Invalid file identifier."
            )

        with self._lock:
            registry = self._read()
            if session_id not in registry:
                raise SessionError(self.NOT_FOUND_ERROR)

            session = registry[session_id]
            if session.get("status") != "active":
                raise SessionError(
                    "Cannot add files to an inactive session."
                )

            files = session.setdefault("files", [])
            if any(
                item.get("file_id") == file_id
                for item in files
            ):
                raise SessionError(
                    "File already registered in this session."
                )

            files.append(file_metadata.copy())
            self._write(registry)

    def update_status(
        self,
        session_id: str,
        status: str,
    ) -> None:

        AccessControl.validate_session_id(session_id)
        allowed_statuses = {
            "active",
            "closed",
        }

        if status not in allowed_statuses:
            raise SessionError(
                "Invalid session status."
            )

        with self._lock:
            registry = self._read()

            if session_id not in registry:
                raise SessionError(self.NOT_FOUND_ERROR)

            registry[session_id]["status"] = status
            self._write(registry)

    def list_sessions(self) -> list[dict]:
        with self._lock:
            registry = self._read()

            return [
                metadata.copy()
                for metadata in registry.values()
            ]

    def delete(self, session_id: str) -> None:
        AccessControl.validate_session_id(session_id)

        with self._lock:
            registry = self._read()

            if session_id not in registry:
                raise SessionError(self.NOT_FOUND_ERROR)

            del registry[session_id]
            self._write(registry)