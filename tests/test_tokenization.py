import re

import pandas as pd
import pytest

from protection.tokenizer import Tokenizer
from protection.masking import Masking


class TestTokenizer:

    @pytest.fixture
    def tokenizer(self):
        return Tokenizer()

    def test_generate_token(self, tokenizer):

        token = tokenizer.generate_token(
            "EMAIL_ADDRESS"
        )

        assert isinstance(token, str)
        assert token.startswith("[")
        assert token.endswith("]")

    def test_tokenize_value(self, tokenizer):

        token_map = {}

        token = tokenizer.tokenize_value(
            "alice@example.com",
            "EMAIL_ADDRESS",
            token_map,
        )

        assert token in token_map.values()
        assert token_map[
            ("EMAIL_ADDRESS", "alice@example.com")
        ] == token

    def test_same_value_same_token(self, tokenizer):

        token_map = {}

        first = tokenizer.tokenize_value(
            "alice@example.com",
            "EMAIL_ADDRESS",
            token_map,
        )

        second = tokenizer.tokenize_value(
            "alice@example.com",
            "EMAIL_ADDRESS",
            token_map,
        )

        assert first == second

    def test_different_values_different_tokens(self, tokenizer):

        token_map = {}

        first = tokenizer.tokenize_value(
            "alice@example.com",
            "EMAIL_ADDRESS",
            token_map,
        )

        second = tokenizer.tokenize_value(
            "bob@example.com",
            "EMAIL_ADDRESS",
            token_map,
        )

        assert first != second

    def test_tokenize_text(self, tokenizer):

        text = "Contact alice@example.com"

        findings = [
            {
                "entity_type": "EMAIL_ADDRESS",
                "start": 8,
                "end": 25,
            }
        ]

        result, token_map = tokenizer.tokenize_text(
            text,
            findings,
        )

        assert "alice@example.com" not in result
        assert len(token_map) == 1

    def test_tokenize_dataframe(self, tokenizer):

        data = pd.DataFrame({
            "email": ["alice@example.com"]
        })

        findings = [
            {
                "column": "email",
                "row": 0,
                "entity_type": "EMAIL_ADDRESS",
                "start": 0,
                "end": 17,
            }
        ]

        result, token_map = tokenizer.tokenize_dataframe(
            data,
            findings,
        )

        assert result.at[0, "email"] != "alice@example.com"
        assert len(token_map) == 1

    def test_token_count(self, tokenizer):

        token_map = {
            ("EMAIL_ADDRESS", "alice@example.com"): "[AID_EMAIL_123]",
            ("PERSON", "Alice"): "[AID_PERSON_456]",
        }

        assert tokenizer.get_token_count(token_map) == 2


class TestMasking:

    def test_mask_value(self):

        result = Masking.mask_value(
            "123456789",
            visible_start=2,
            visible_end=2,
        )

        assert result == "12*****89"

    def test_mask_email(self):

        result = Masking().mask_email(
            "alice@example.com"
        )

        assert result == "a****@example.com"

    def test_mask_phone(self):

        result = Masking().mask_phone(
            "0612345678"
        )

        assert result == "******5678"