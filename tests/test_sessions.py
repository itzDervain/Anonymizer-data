import pytest

from sessions.session_manager import SessionManager
from sessions.session_identifier import SessionIdentifier
from sessions.session_registry import SessionRegistry
from sessions.session_validator import SessionValidator

from core.exceptions import SessionError


class TestSessionIdentifier:

    def test_generate_session_id(self):

        session_id = SessionIdentifier.generate()

        assert isinstance(session_id, str)
        assert SessionIdentifier.validate(session_id)

    def test_generate_unique_session_ids(self):

        first = SessionIdentifier.generate()
        second = SessionIdentifier.generate()

        assert first != second

    def test_fingerprint(self):

        session_id = SessionIdentifier.generate()

        first = SessionIdentifier.fingerprint(session_id)
        second = SessionIdentifier.fingerprint(session_id)

        assert first == second


class TestSessionRegistry:

    @pytest.fixture
    def registry(self, tmp_path):

        return SessionRegistry(
            storage_dir=tmp_path
        )

    def test_register_and_get_session(self, registry):

        metadata = {
            "session_id": SessionIdentifier.generate(),
            "created_at": "2026-01-01T10:00:00+00:00",
            "status": "active",
            "files": [],
        }

        registry.register(metadata)

        result = registry.get(metadata["session_id"])

        assert result["status"] == "active"

    def test_register_duplicate_session(self, registry):

        metadata = {
            "session_id": SessionIdentifier.generate(),
            "created_at": "2026-01-01T10:00:00+00:00",
            "status": "active",
            "files": [],
        }

        registry.register(metadata)

        with pytest.raises(SessionError):
            registry.register(metadata)

    def test_add_file(self, registry):

        session_id = SessionIdentifier.generate()

        registry.register({
            "session_id": session_id,
            "created_at": "2026-01-01T10:00:00+00:00",
            "status": "active",
            "files": [],
        })

        registry.add_file(
            session_id,
            {
                "file_id": "file_001",
                "filename": "data.csv",
                "format": "csv",
                "registered_at": "2026-01-01T10:00:00+00:00",
            },
        )

        assert len(registry.get(session_id)["files"]) == 1

    def test_close_session(self, registry):

        session_id = SessionIdentifier.generate()

        registry.register({
            "session_id": session_id,
            "created_at": "2026-01-01T10:00:00+00:00",
            "status": "active",
            "files": [],
        })

        registry.update_status(session_id, "closed")

        assert registry.get(session_id)["status"] == "closed"


class TestSessionValidator:

    def test_valid_session_metadata(self):

        metadata = {
            "session_id": SessionIdentifier.generate(),
            "created_at": "2026-01-01T10:00:00+00:00",
            "status": "active",
            "files": [],
        }

        assert SessionValidator.validate_metadata(metadata)

    def test_invalid_session_metadata(self):

        with pytest.raises(SessionError):
            SessionValidator.validate_metadata({
                "session_id": "invalid",
            })