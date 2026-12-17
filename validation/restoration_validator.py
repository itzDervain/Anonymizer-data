import re
import pandas as pd
from core.exceptions import ValidationError

class RestorationValidator:
    TOKEN_PATTERN = re.compile(
        r"\[[A-Z0-9_]+\]"
    )

    @classmethod
    def validate_input(
        cls,
        data,
        token_map: dict,
    ) -> bool:

        if not isinstance(token_map, dict):
            raise ValidationError(
                "Invalid token mapping."
            )

        if not isinstance(data, (str, pd.DataFrame)):
            raise ValidationError(
                "Unsupported restoration input."
            )

        cls._validate_mapping(token_map)
        return True

    @classmethod
    def _validate_mapping(cls, token_map: dict) -> None:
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
                    "Duplicate tokens in mapping."
                )

            tokens.add(token)

    @classmethod
    def find_unresolved_tokens(cls, data) -> list[str]:
        found = set()

        def inspect(value):
            if isinstance(value, str):
                found.update(
                    cls.TOKEN_PATTERN.findall(value)
                )

        if isinstance(data, str):
            inspect(data)

        elif isinstance(data, pd.DataFrame):
            for column in data.columns:
                for value in data[column]:
                    inspect(value)

        else:
            raise ValidationError(
                "Unsupported restoration input."
            )
        return sorted(found)