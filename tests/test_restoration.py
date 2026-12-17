import pandas as pd
import pytest
from restoration.detokenizer import Detokenizer
from restoration.token_matcher import TokenMatcher
from restoration.restoration_engine import RestorationEngine
from core.exceptions import RestorationError

class TestDetokenizer:

    @pytest.fixture
    def token_map(self):

        return {
            ("EMAIL_ADDRESS", "alice@example.com"): "[EMAIL_ADDRESS_001]",
            ("PERSON", "Alice"): "[PERSON_001]",
        }

    def test_detokenize_text(self, token_map):
        text = "Contact [EMAIL_ADDRESS_001]"

        result = Detokenizer().detokenize_text(
            text,
            token_map,
        )

        assert result == "Contact alice@example.com"

    def test_detokenize_multiple_tokens(self, token_map):
        text = "[PERSON_001] - [EMAIL_ADDRESS_001]"

        result = Detokenizer().detokenize_text(
            text,
            token_map,
        )

        assert result == "Alice - alice@example.com"

    def test_unknown_token_preserved(self, token_map):
        text = "[UNKNOWN_001]"

        result = Detokenizer().detokenize_text(
            text,
            token_map,
        )

        assert result == "[UNKNOWN_001]"

    def test_detokenize_dataframe(self, token_map):
        data = pd.DataFrame({
            "name": ["[PERSON_001]"],
            "email": ["[EMAIL_ADDRESS_001]"],
        })

        result = Detokenizer().detokenize_dataframe(
            data,
            token_map,
        )

        assert result.at[0, "name"] == "Alice"
        assert result.at[0, "email"] == "alice@example.com"

    def test_original_dataframe_unchanged(self, token_map):
        data = pd.DataFrame({
            "name": ["[PERSON_001]"]
        })

        Detokenizer().detokenize_dataframe(
            data,
            token_map,
        )

        assert data.at[0, "name"] == "[PERSON_001]"

    def test_invalid_text(self, token_map):
        with pytest.raises(RestorationError):
            Detokenizer().detokenize_text(
                123,
                token_map,
            )


class TestTokenMatcher:
    def test_extract_tokens(self):

        tokens = TokenMatcher.extract_tokens(
            "Hello [PERSON_001] [EMAIL_ADDRESS_002]"
        )

        assert tokens == [
            "[PERSON_001]",
            "[EMAIL_ADDRESS_002]",
        ]

    def test_match_text(self):
        token_map = {
            ("PERSON", "Alice"): "[PERSON_001]"
        }

        result = TokenMatcher.match_text(
            "Hello [PERSON_001]",
            token_map,
        )

        assert result["is_valid"] is True
        assert result["match_count"] == 1

    def test_detect_unknown_tokens(self):
        token_map = {
            ("PERSON", "Alice"): "[PERSON_001]"
        }

        result = TokenMatcher.match_text(
            "[PERSON_001] [UNKNOWN_001]",
            token_map,
        )

        assert result["is_valid"] is False
        assert result["unmatched_count"] == 1

    def test_match_dataframe(self):
        token_map = {
            ("PERSON", "Alice"): "[PERSON_001]"
        }

        data = pd.DataFrame({
            "name": ["[PERSON_001]"]
        })

        result = TokenMatcher.match_dataframe(
            data,
            token_map,
        )

        assert result["is_valid"] is True


class TestRestorationEngine:

    def test_restore_text(self, tmp_path):
        from security.token_vault import TokenVault

        vault = TokenVault()
        session_id = "test_session_123456789"

        token_map = {
            ("PERSON", "Alice"): "[PERSON_001]"
        }

        vault.save(session_id, token_map)
        engine = RestorationEngine(
            token_vault=vault
        )

        result = engine.restore_text(
            "Hello [PERSON_001]",
            session_id,
        )

        assert result == "Hello Alice"