import re
from typing import Any
import pandas as pd
from core.exceptions import RestorationError

class RestorationValidator:
    TOKEN_PATTERN = re.compile(
        r"\[[A-Z0-9_]+\]"
    )

    @classmethod
    def validate_token_map(cls, token_map: dict) -> bool:
        if not isinstance(token_map, dict):
            raise RestorationError(
                "Invalid token mapping."
            )

        tokens = set()

        for key, token in token_map.items():
            if (
                not isinstance(key, tuple)
                or len(key) != 2
                or not all(isinstance(item, str) for item in key)
            ):
                raise RestorationError(
                    "Invalid token mapping key."
                )

            if not isinstance(token, str):
                raise RestorationError(
                    "Invalid token value."
                )

            if not cls.TOKEN_PATTERN.fullmatch(token):
                raise RestorationError(
                    f"Invalid token format: {token}"
                )

            if token in tokens:
                raise RestorationError(
                    "Duplicate tokens detected."
                )

            tokens.add(token)

        return True

    @classmethod
    def validate_dataframe(
        cls,
        data: pd.DataFrame,
        token_map: dict,
    ) -> bool:

        if not isinstance(data, pd.DataFrame):
            raise RestorationError(
                "Expected a pandas DataFrame."
            )

        cls.validate_token_map(token_map)

        if data.columns.duplicated().any():
            raise RestorationError(
                "Duplicate columns detected."
            )

        return True

    @classmethod
    def validate_text(
        cls,
        text: str,
        token_map: dict,
    ) -> bool:

        if not isinstance(text, str):
            raise RestorationError(
                "Expected a string."
            )

        cls.validate_token_map(token_map)

        return True

    @classmethod
    def find_unknown_tokens(
        cls,
        data: Any,
        token_map: dict,
    ) -> list[str]:

        known_tokens = set(token_map.values())
        unknown_tokens = set()

        def inspect(value):
            if isinstance(value, str):
                for token in cls.TOKEN_PATTERN.findall(value):
                    if token not in known_tokens:
                        unknown_tokens.add(token)

        if isinstance(data, pd.DataFrame):
            for column in data.columns:
                for value in data[column]:
                    inspect(value)

        elif isinstance(data, str):
            inspect(data)

        else:
            raise RestorationError(
                "Unsupported data type."
            )

        return sorted(unknown_tokens)