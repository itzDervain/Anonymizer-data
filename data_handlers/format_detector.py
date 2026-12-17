from pathlib import Path
from typing import Any
import pandas as pd
from core.constants import DataFormat
from core.exceptions import FormatError

class FormatDetector:
    EXTENSION_MAP = {
        ".csv": DataFormat.CSV.value,
        ".xlsx": DataFormat.EXCEL.value,
        ".xls": DataFormat.EXCEL_LEGACY.value,
        ".json": DataFormat.JSON.value,
    }

    @classmethod
    def detect(
        cls,
        source: Any,
        format_hint: str | None = None,
    ) -> str:

        if format_hint is not None:
            normalized = format_hint.lower().lstrip(".")
            aliases = {
                "dataframe": DataFormat.DATAFRAME.value,
                "df": DataFormat.DATAFRAME.value,
                "csv": DataFormat.CSV.value,
                "xlsx": DataFormat.EXCEL.value,
                "xls": DataFormat.EXCEL_LEGACY.value,
                "excel": DataFormat.EXCEL.value,
                "json": DataFormat.JSON.value,
            }

            if normalized not in aliases:
                raise FormatError(
                    f"Unsupported format: {format_hint}"
                )

            return aliases[normalized]

        if isinstance(source, pd.DataFrame):
            return DataFormat.DATAFRAME.value

        if isinstance(source, (str, Path)):
            path = Path(source)
            extension = path.suffix.lower()

            if extension not in cls.EXTENSION_MAP:
                raise FormatError(
                    f"Unsupported file extension: {extension}"
                )
            return cls.EXTENSION_MAP[extension]

        raise FormatError(
            "Unable to determine data format."
        )