from typing import Any
import pandas as pd
from core.exceptions import ValidationError
from core.constants import DataFormat

class DataValidator:
    @staticmethod
    def validate(
        data: Any,
        data_format: str,
    ) -> bool:

        if data is None:
            raise ValidationError(
                "Data cannot be empty."
            )

        if not isinstance(data, pd.DataFrame):
            raise ValidationError(
                "Data must be a pandas DataFrame."
            )

        if data_format not in [
            item.value for item in DataFormat
        ]:
            raise ValidationError(
                f"Unsupported data format: {data_format}"
            )

        if len(data.columns) == 0:
            raise ValidationError(
                "DataFrame contains no columns."
            )

        if data.columns.duplicated().any():
            raise ValidationError(
                "Duplicate column names detected."
            )

        if not all(isinstance(col, str) for col in data.columns):
            raise ValidationError(
                "All column names must be strings."
            )

        if data.empty:
            raise ValidationError(
                "DataFrame contains no records."
            )

        return True

    @staticmethod
    def validate_columns(data: pd.DataFrame) -> bool:
        if not isinstance(data, pd.DataFrame):
            raise ValidationError(
                "Invalid DataFrame."
            )

        if data.columns.hasnans:
            raise ValidationError(
                "Column names cannot contain null values."
            )

        return True

    @staticmethod
    def validate_size(
        data: pd.DataFrame,
        max_size_mb: int = 100,
    ) -> bool:

        memory_usage = data.memory_usage(
            index=True,
            deep=True
        ).sum()

        size_mb = memory_usage / (1024 * 1024)
        if size_mb > max_size_mb:
            raise ValidationError(
                f"Data size exceeds the limit of {max_size_mb} MB."
            )
        return True