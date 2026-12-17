import re
from typing import Any
import pandas as pd
from core.exceptions import ValidationError

class TokenConsistency:
    TOKEN_PATTERN = re.compile(
        r"\[[A-Z0-9_]+\]"
    )

    @classmethod
    def extract_tokens(cls, value: Any) -> list[str]:
        if not isinstance(value, str):
            return []

        return cls.TOKEN_PATTERN.findall(value)

    @classmethod
    def validate_token_map(cls, token_map: dict) -> bool:
        if not isinstance(token_map, dict):
            raise ValidationError(
                "Token map must be a dictionary."
            )

        tokens = set()
        for key, token in token_map.items():

            if (
                not isinstance(key, tuple)
                or len(key) != 2
                or not all(isinstance(item, str) for item in key)
            ):
                raise ValidationError(
                    "Invalid token mapping key."
                )

            if not isinstance(token, str):
                raise ValidationError(
                    "Invalid token value."
                )

            if not cls.TOKEN_PATTERN.fullmatch(token):
                raise ValidationError(
                    "Invalid token format."
                )

            if token in tokens:
                raise ValidationError(
                    "Duplicate tokens detected."
                )

            tokens.add(token)
        return True

    @classmethod
    def validate_text(
        cls,
        text: str,
        token_map: dict,
    ) -> dict[str, Any]:

        if not isinstance(text, str):
            raise ValidationError(
                "Expected a string."
            )

        cls.validate_token_map(token_map)

        found = set(cls.extract_tokens(text))
        known = set(token_map.values())

        return {
            "valid": found.issubset(known),
            "found_tokens": sorted(found),
            "unknown_tokens": sorted(found - known),
            "missing_tokens": sorted(known - found),
        }

    @classmethod
    def validate_dataframe(
        cls,
        data: pd.DataFrame,
        token_map: dict,
    ) -> dict[str, Any]:

        if not isinstance(data, pd.DataFrame):
            raise ValidationError(
                "Expected a pandas DataFrame."
            )

        cls.validate_token_map(token_map)

        found = set()

        for column in data.columns:
            for value in data[column]:
                found.update(
                    cls.extract_tokens(value)
                )

        known = set(token_map.values())

        return {
            "valid": found.issubset(known),
            "found_tokens": sorted(found),
            "unknown_tokens": sorted(found - known),
            "missing_tokens": sorted(known - found),
        }