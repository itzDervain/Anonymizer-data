import hashlib
import secrets
import re
from core.exceptions import SessionError

class SessionIdentifier:

    @staticmethod
    def generate() -> str:
        return secrets.token_urlsafe(32)

    @staticmethod
    def validate(session_id: str) -> bool:
        if not isinstance(session_id, str):
            raise SessionError(
                "Session identifier must be a string."
            )

        if not re.fullmatch(
            r"[A-Za-z0-9_-]{16,128}",
            session_id,
        ):
            raise SessionError(
                "Invalid session identifier format."
            )

        return True

    @staticmethod
    def fingerprint(session_id: str) -> str:
        SessionIdentifier.validate(session_id)

        return hashlib.sha256(
            session_id.encode("utf-8")
        ).hexdigest()

    @staticmethod
    def generate_file_id() -> str:
        return secrets.token_hex(16)