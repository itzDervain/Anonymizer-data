from typing import Any
import pandas as pd
from core.exceptions import ProtectionError

class Suppression:

    @staticmethod
    def suppress_value(
        value: Any,
        replacement: Any = None,
    ) -> Any:

        return replacement

    def suppress_columns(
        self,
        data: pd.DataFrame,
        columns: list[str],
        replacement: Any = None,
    ) -> pd.DataFrame:

        if not isinstance(data, pd.DataFrame):
            raise ProtectionError(
                "Expected a pandas DataFrame."
            )

        result = data.copy(deep=True)
        missing = [
            column for column in columns
            if column not in result.columns
        ]

        if missing:
            raise ProtectionError(
                f"Columns not found: {missing}"
            )

        for column in columns:
            result[column] = replacement

        return result

    def suppress_rows(
        self,
        data: pd.DataFrame,
        rows: list,
    ) -> pd.DataFrame:

        if not isinstance(data, pd.DataFrame):
            raise ProtectionError(
                "Expected a pandas DataFrame."
            )

        missing = [
            row for row in rows
            if row not in data.index
        ]

        if missing:
            raise ProtectionError(
                f"Rows not found: {missing}"
            )

        return data.drop(
            index=rows
        ).copy(deep=True)

    def suppress_cells(
        self,
        data: pd.DataFrame,
        cells: list[dict],
        replacement: Any = None,
    ) -> pd.DataFrame:

        if not isinstance(data, pd.DataFrame):
            raise ProtectionError(
                "Expected a pandas DataFrame."
            )

        result = data.copy(deep=True)

        for cell in cells:
            column = cell.get("column")
            row = cell.get("row")

            if column not in result.columns:
                raise ProtectionError(
                    f"Column not found: {column}"
                )

            if row not in result.index:
                raise ProtectionError(
                    f"Row not found: {row}"
                )

            result.at[row, column] = replacement

        return result