from pathlib import Path
from typing import Union
import pandas as pd
from core.exceptions import FormatError, ValidationError

class ExcelHandler:
    @staticmethod
    def load(
        source: Union[str, Path],
        sheet_name=0,
    ) -> pd.DataFrame:

        path = Path(source)

        if not path.exists():
            raise FormatError(
                f"Excel file not found: {path}"
            )

        if path.suffix.lower() not in (".xlsx", ".xls"):
            raise FormatError(
                "Expected an Excel file."
            )

        try:
            data = pd.read_excel(
                path,
                sheet_name=sheet_name,
                engine=None,
            )

            if isinstance(data, dict):
                raise FormatError(
                    "Multiple sheets returned. Specify one sheet."
                )

            return data

        except FormatError:
            raise

        except Exception as exc:
            raise FormatError(
                f"Unable to read Excel file: {exc}"
            ) from exc

    @staticmethod
    def save(
        data: pd.DataFrame,
        destination: Union[str, Path],
        sheet_name: str = "Sheet1",
    ) -> Path:

        if not isinstance(data, pd.DataFrame):
            raise ValidationError(
                "Data must be a pandas DataFrame."
            )

        path = Path(destination)

        if path.suffix.lower() != ".xlsx":
            raise FormatError(
                "Destination must have a .xlsx extension."
            )

        path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        try:
            data.to_excel(
                path,
                index=False,
                sheet_name=sheet_name,
                engine="openpyxl",
            )

            return path

        except Exception as exc:
            raise FormatError(
                f"Unable to save Excel file: {exc}"
            ) from exc

    @staticmethod
    def get_sheets(
        source: Union[str, Path]
    ) -> list:

        path = Path(source)

        if not path.exists():
            raise FormatError(
                f"Excel file not found: {path}"
            )

        try:
            excel_file = pd.ExcelFile(path)

            return excel_file.sheet_names

        except Exception as exc:
            raise FormatError(
                f"Unable to retrieve Excel sheets: {exc}"
            ) from exc

    @staticmethod
    def validate(data: pd.DataFrame) -> bool:

        if not isinstance(data, pd.DataFrame):
            raise ValidationError(
                "Invalid Excel data."
            )

        if data.columns.duplicated().any():
            raise ValidationError(
                "Excel contains duplicate column names."
            )

        return True