import re
import secrets
from typing import Any
import pandas as pd
from core.config import settings
from core.exceptions import TokenError

class Tokenizer:

    def __init__(self, prefix: str = settings.token_prefix):
        self.prefix = prefix.upper()

    def generate_token(self, entity_type: str) -> str:
        if not entity_type:
            raise TokenError("Entity type cannot be empty.")

        normalized_type = re.sub(
            r"[^A-Z0-9_]",
            "_",
            entity_type.upper()
        )

        return (
            f"[{self.prefix}_{normalized_type}_"
            f"{secrets.token_hex(8).upper()}]"
        )

    def tokenize_value(
        self,
        value: Any,
        entity_type: str,
        token_map: dict,
    ) -> str:

        if value is None:
            raise TokenError("Cannot tokenize an empty value.")

        original = str(value)
        key = (entity_type, original)

        if key not in token_map:
            token_map[key] = self.generate_token(entity_type)

        return token_map[key]

    def tokenize_text(
        self,
        text: str,
        findings: list[dict],
        token_map: dict | None = None,
        session_id: str | None = None,
        token_vault=None,
    ) -> tuple[str, dict]:

        if not isinstance(text, str):
            raise TokenError("Input must be a string.")

        if token_map is None:
            token_map = {}

        replacements = sorted(
            findings,
            key=lambda item: item["start"],
            reverse=True,
        )

        result = text
        previous_start = len(text)

        for finding in replacements:
            start = finding.get("start")
            end = finding.get("end")
            entity_type = finding.get("entity_type")

            if (
                not isinstance(start, int)
                or not isinstance(end, int)
                or start < 0
                or end > len(text)
                or start >= end
                or end > previous_start
                or not entity_type
            ):
                continue

            original = text[start:end]

            token = self.tokenize_value(
                original,
                entity_type,
                token_map,
            )

            result = (
                result[:start]
                + token
                + result[end:]
            )
            previous_start = start

        self._save_vault(
            token_map,
            session_id,
            token_vault,
        )

        return result, token_map

    def tokenize_dataframe(
        self,
        data: pd.DataFrame,
        findings: list[dict],
        session_id: str | None = None,
        token_vault=None,
    ) -> tuple[pd.DataFrame, dict]:

        if not isinstance(data, pd.DataFrame):
            raise TokenError("Expected a pandas DataFrame.")

        result = data.copy(deep=True)

        token_map = {}
        grouped = {}

        for finding in findings:
            column = finding.get("column")
            row = finding.get("row")

            if column not in result.columns:
                continue

            if row not in result.index:
                continue

            grouped.setdefault(
                (column, row),
                []
            ).append(finding)

        for (column, row), cell_findings in grouped.items():
            value = result.at[row, column]
            if not isinstance(value, str):
                continue

            tokenized, _ = self.tokenize_text(
                value,
                cell_findings,
                token_map,
            )

            result.at[row, column] = tokenized

        self._save_vault(
            token_map,
            session_id,
            token_vault,
        )

        return result, token_map

    @staticmethod
    def _save_vault(
        token_map: dict,
        session_id: str | None,
        token_vault,
    ) -> None:

        if token_vault is None:
            if session_id is not None:
                raise TokenError(
                    "A token vault is required when a session ID is provided."
                )
            return

        if not session_id:
            raise TokenError(
                "A session ID is required to save token mappings."
            )

        token_vault.save(
            session_id,
            token_map,
        )

    @staticmethod
    def get_token_count(token_map: dict) -> int:
        return len(token_map)