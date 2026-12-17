from typing import Any
import pandas as pd
from core.exceptions import RestorationError
from security.token_vault import TokenVault
from restoration.detokenizer import Detokenizer


class RestorationEngine:
    def __init__(
        self,
        token_vault: TokenVault | None = None,
        detokenizer: Detokenizer | None = None,
    ):

        self.token_vault = token_vault or TokenVault()
        self.detokenizer = detokenizer or Detokenizer()

    def restore_dataframe(
        self,
        data: pd.DataFrame,
        session_id: str,
    ) -> pd.DataFrame:

        if not isinstance(data, pd.DataFrame):
            raise RestorationError(
                "Expected a pandas DataFrame."
            )

        try:
            token_map = self.token_vault.load(
                session_id
            )

            return self.detokenizer.detokenize_dataframe(
                data,
                token_map,
            )

        except Exception as exc:
            raise RestorationError(
                f"Data restoration failed: {exc}"
            ) from exc

    def restore_text(
        self,
        text: str,
        session_id: str,
    ) -> str:

        if not isinstance(text, str):
            raise RestorationError(
                "Expected a string."
            )

        try:
            token_map = self.token_vault.load(
                session_id
            )

            return self.detokenizer.detokenize_text(
                text,
                token_map,
            )

        except Exception as exc:
            raise RestorationError(
                f"Text restoration failed: {exc}"
            ) from exc

    def restore_value(
        self,
        value: Any,
        session_id: str,
    ) -> Any:

        try:
            token_map = self.token_vault.load(
                session_id
            )

            return self.detokenizer.detokenize_value(
                value,
                token_map,
            )

        except Exception as exc:
            raise RestorationError(
                f"Value restoration failed: {exc}"
            ) from exc