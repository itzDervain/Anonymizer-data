from pathlib import Path
from typing import Union
import pandas as pd
from core.config import settings
from core.exceptions import FormatError, ValidationError

class CSVHandler:
    @staticmethod
    def load(
        source: Union[str, Path],
        encoding: str = settings.default_encoding,
        separator: str = ",",
    ) -> pd.DataFrame:

        path = Path(source)

        if not path.exists():
            raise FormatError(
                f"CSV file not found: {path}"
            )

        if path.suffix.lower() != ".csv":
            raise FormatError(
                "Expected a CSV file."
            )

        try:
            data = pd.read_csv(
                path,
                encoding=encoding,
                sep=separator,
            )

            return data

        except Exception as exc:
            raise FormatError(
                f"Unable to read CSV file: {exc}"
            ) from exc

    @staticmethod
    def save(
        data: pd.DataFrame,
        destination: Union[str, Path],
        encoding: str = settings.default_encoding,
        separator: str = ",",
    ) -> Path:

        if not isinstance(data, pd.DataFrame):
            raise ValidationError(
                "Data must be a pandas DataFrame."
            )

        path = Path(destination)

        if path.suffix.lower() != ".csv":
            raise FormatError(
                "Destination must have a .csv extension."
            )

        path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        try:
            data.to_csv(
                path,
                index=False,
                encoding=encoding,
                sep=separator,
            )

            return path

        except Exception as exc:
            raise FormatError(
                f"Unable to save CSV file: {exc}"
            ) from exc

    @staticmethod
    def validate(data: pd.DataFrame) -> bool:

        if not isinstance(data, pd.DataFrame):
            raise ValidationError(
                "Invalid CSV data."
            )

        if data.columns.duplicated().any():
            raise ValidationError(
                "CSV contains duplicate column names."
            )

        return True