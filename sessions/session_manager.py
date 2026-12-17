import secrets
from datetime import datetime, timezone
from core.exceptions import SessionError
from security.token_vault import TokenVault
from sessions.session_registry import SessionRegistry

class SessionManager:

    def __init__(
        self,
        token_vault: TokenVault | None = None,
        registry: SessionRegistry | None = None,
    ):

        self.token_vault = token_vault or TokenVault()
        self.registry = registry or SessionRegistry()

    @staticmethod
    def generate_session_id() -> str:
        return secrets.token_urlsafe(32)

    def create_session(self) -> dict:
        session_id = self.generate_session_id()

        metadata = {
            "session_id": session_id,
            "created_at": datetime.now(
                timezone.utc
            ).isoformat(),
            "status": "active",
            "files": [],
        }

        try:
            self.registry.register(metadata)
            return metadata.copy()

        except Exception as exc:
            raise SessionError(
                "Unable to create session."
            ) from exc

    def get_session(self, session_id: str) -> dict:
        try:
            return self.registry.get(session_id)

        except Exception as exc:
            raise SessionError(
                "Unable to retrieve session."
            ) from exc

    def register_file(
        self,
        session_id: str,
        file_id: str,
        filename: str,
        file_format: str,
    ) -> dict:

        try:
            session = self.registry.get(session_id)
            file_metadata = {
                "file_id": file_id,
                "filename": filename,
                "format": file_format,
                "registered_at": datetime.now(
                    timezone.utc
                ).isoformat(),
            }

            self.registry.add_file(
                session,
                file_metadata,
            )

            return file_metadata

        except Exception as exc:
            raise SessionError(
                "Unable to register file."
            ) from exc

    def close_session(self, session_id: str) -> None:
        try:
            self.registry.update_status(
                session_id,
                "closed",
            )

        except Exception as exc:
            raise SessionError(
                "Unable to close session."
            ) from exc