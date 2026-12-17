import re
from typing import Any
import pandas as pd
from core.exceptions import RestorationError

class TokenMatcher:
    TOKEN_PATTERN = re.compile(
        r"\[[A-Z0-9_]+\]"
    )

    def __init__(self):
        pass

    @classmethod
    def extract_tokens(cls, text: str) -> list[str]:
        if not isinstance(text, str):
            return []

        return cls.TOKEN_PATTERN.findall(text)

    @classmethod
    def match_text(
        cls,
        text: str,
        token_map: dict,
    ) -> dict[str, Any]:

        if not isinstance(text, str):
            raise RestorationError(
                "Expected a string."
            )

        known_tokens = set(token_map.values())
        found_tokens = set(cls.extract_tokens(text))

        matched = found_tokens.intersection(
            known_tokens
        )

        unmatched = found_tokens.difference(
            known_tokens
        )

        return {
            "matched_tokens": sorted(matched),
            "unmatched_tokens": sorted(unmatched),
            "match_count": len(matched),
            "unmatched_count": len(unmatched),
            "is_valid": len(unmatched) == 0,
        }

    @classmethod
    def match_dataframe(
        cls,
        data: pd.DataFrame,
        token_map: dict,
    ) -> dict[str, Any]:

        if not isinstance(data, pd.DataFrame):
            raise RestorationError(
                "Expected a pandas DataFrame."
            )

        known_tokens = set(token_map.values())
        found_tokens = set()

        for column in data.columns:
            for value in data[column]:
                if isinstance(value, str):
                    found_tokens.update(
                        cls.extract_tokens(value)
                    )

        matched = found_tokens.intersection(
            known_tokens
        )

        unmatched = found_tokens.difference(
            known_tokens
        )

        return {
            "matched_tokens": sorted(matched),
            "unmatched_tokens": sorted(unmatched),
            "match_count": len(matched),
            "unmatched_count": len(unmatched),
            "is_valid": len(unmatched) == 0,
        }

    @classmethod
    def get_token_statistics(
        cls,
        data: Any,
        token_map: dict,
    ) -> dict[str, int]:

        if isinstance(data, str):
            found = cls.extract_tokens(data)

        elif isinstance(data, pd.DataFrame):
            found = []

            for column in data.columns:
                for value in data[column]:
                    if isinstance(value, str):
                        found.extend(
                            cls.extract_tokens(value)
                        )

        else:
            raise RestorationError(
                "Unsupported data type."
            )

        unique_tokens = set(found)
        known_tokens = set(token_map.values())

        return {
            "total_occurrences": len(found),
            "unique_tokens": len(unique_tokens),
            "known_tokens": len(unique_tokens.intersection(known_tokens)),
            "unknown_tokens": len(unique_tokens.difference(known_tokens)),
        }