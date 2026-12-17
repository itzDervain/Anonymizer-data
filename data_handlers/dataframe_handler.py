import pandas as pd
from core.exceptions import FormatError, ValidationError

class DataFrameHandler:
    @staticmethod
    def load(source: pd.DataFrame) -> pd.DataFrame:
        if not isinstance(source, pd.DataFrame):
            raise FormatError(
                "Source must be a pandas DataFrame."
            )

        return source.copy(deep=True)

    @staticmethod
    def save(data: pd.DataFrame) -> pd.DataFrame:
        if not isinstance(data, pd.DataFrame):
            raise FormatError(
                "Data must be a pandas DataFrame."
            )

        return data.copy(deep=True)

    @staticmethod
    def validate(data: pd.DataFrame) -> bool:
        if not isinstance(data, pd.DataFrame):
            raise ValidationError(
                "Invalid DataFrame."
            )

        if data.columns.empty:
            raise ValidationError(
                "DataFrame has no columns."
            )

        if data.columns.duplicated().any():
            raise ValidationError(
                "DataFrame contains duplicate column names."
            )

        return True

    @staticmethod
    def get_columns(data: pd.DataFrame) -> list:
        return data.columns.tolist()

    @staticmethod
    def get_shape(data: pd.DataFrame) -> tuple:
        return data.shape