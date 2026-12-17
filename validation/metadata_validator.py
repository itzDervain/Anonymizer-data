from typing import Any
import pandas as pd
from core.exceptions import ValidationError

class MetadataValidator:
    REQUIRED_FILE_FIELDS = {
        "filename",
        "format",
        "size_bytes",
    }

    SUPPORTED_FORMATS = {
        "csv",
        "excel",
        "json",
    }

    @classmethod
    def validate_file_metadata(
        cls,
        metadata: dict,
    ) -> bool:

        if not isinstance(metadata, dict):
            raise ValidationError(
                "File metadata must be a dictionary."
            )

        missing = cls.REQUIRED_FILE_FIELDS - metadata.keys()
        if missing:
            raise ValidationError(
                f"Missing metadata fields: {sorted(missing)}"
            )

        if metadata["format"] not in cls.SUPPORTED_FORMATS:
            raise ValidationError(
                "Unsupported file format."
            )

        if not isinstance(metadata["filename"], str):
            raise ValidationError(
                "Invalid filename."
            )

        if (
            not isinstance(metadata["size_bytes"], int)
            or metadata["size_bytes"] < 0
        ):
            raise ValidationError(
                "Invalid file size."
            )

        return True

    @staticmethod
    def validate_dataframe_metadata(
        data: pd.DataFrame,
        metadata: dict[str, Any],
    ) -> bool:

        if not isinstance(data, pd.DataFrame):
            raise ValidationError(
                "Expected a pandas DataFrame."
            )

        if not isinstance(metadata, dict):
            raise ValidationError(
                "Invalid DataFrame metadata."
            )

        expected_rows = metadata.get("row_count")
        expected_columns = metadata.get("column_count")

        if expected_rows is not None and expected_rows != len(data):
            raise ValidationError(
                "DataFrame row count mismatch."
            )

        if (
            expected_columns is not None
            and expected_columns != len(data.columns)
        ):
            raise ValidationError(
                "DataFrame column count mismatch."
            )

        return True

    @staticmethod
    def validate_columns(
        columns: list,
    ) -> bool:

        if not isinstance(columns, list):
            raise ValidationError(
                "Columns must be provided as a list."
            )

        if not all(
            isinstance(column, str)
            for column in columns
        ):
            raise ValidationError(
                "Column names must be strings."
            )

        if len(columns) != len(set(columns)):
            raise ValidationError(
                "Duplicate column names detected."
            )

        return True