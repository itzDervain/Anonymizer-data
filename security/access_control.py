import re
from core.exceptions import SessionError

class AccessControl:
    ALLOWED_OPERATIONS = {
        "create",
        "read",
        "update",
        "restore",
        "delete",
    }

    SESSION_PATTERN = re.compile(
        r"^[A-Za-z0-9_-]{16,128}$"
    )

    @classmethod
    def validate_session_id(
        cls,
        session_id: str,
    ) -> bool:

        if not isinstance(session_id, str):
            raise SessionError(
                "Invalid session identifier."
            )

        if not cls.SESSION_PATTERN.fullmatch(session_id):
            raise SessionError(
                "Invalid session identifier."
            )

        return True

    @classmethod
    def authorize(
        cls,
        operation: str,
        session_id: str,
    ) -> bool:

        cls.validate_session_id(session_id)

        if operation not in cls.ALLOWED_OPERATIONS:
            raise SessionError(
                f"Unauthorized operation: {operation}"
            )

        return True

    @classmethod
    def authorize_session_access(
        cls,
        session_id: str,
        requested_session_id: str,
    ) -> bool:

        cls.validate_session_id(session_id)
        cls.validate_session_id(requested_session_id)

        if session_id != requested_session_id:
            raise SessionError(
                "Access to this session is not authorized."
            )

        return True