import re
from typing import Any
import pandas as pd
from core.exceptions import RestorationError

class Detokenizer:
    TOKEN_PATTERN = re.compile(
        r"\[([A-Z0-9_]+)\]"
    )

    def detokenize_text(
        self,
        text: str,
        token_map: dict,
    ) -> str:

        if not isinstance(text, str):
            raise RestorationError(
                "Input must be a string."
            )

        if not isinstance(token_map, dict):
            raise RestorationError(
                "Invalid token mapping."
            )

        reverse_map = {
            token: original
            for (_, original), token in token_map.items()
        }

        def replace_token(match):
            token = match.group(0)
            return reverse_map.get(token, token)

        return self.TOKEN_PATTERN.sub(
            replace_token,
            text,
        )

    def detokenize_dataframe(
        self,
        data: pd.DataFrame,
        token_map: dict,
    ) -> pd.DataFrame:

        if not isinstance(data, pd.DataFrame):
            raise RestorationError(
                "Expected a pandas DataFrame."
            )

        result = data.copy(deep=True)
        for column in result.columns:

            result[column] = result[column].apply(
                lambda value: (
                    self.detokenize_text(value, token_map)
                    if isinstance(value, str)
                    else value
                )
            )

        return result

    def detokenize_value(
        self,
        value: Any,
        token_map: dict,
    ) -> Any:

        if isinstance(value, str):
            return self.detokenize_text(
                value,
                token_map,
            )

        return value