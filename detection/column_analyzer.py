from typing import Any
import pandas as pd
from core.exceptions import DetectionError

class ColumnAnalyzer:
    def analyze(self, data: pd.DataFrame) -> list[dict[str, Any]]:
        if not isinstance(data, pd.DataFrame):
            raise DetectionError(
                "Column analysis requires a pandas DataFrame."
            )

        results = []
        try:
            for column in data.columns:
                values = data[column].dropna()
                sample = values.astype(str).head(100)

                results.append({
                    "column": column,
                    "dtype": str(data[column].dtype),
                    "total_values": len(data[column]),
                    "non_null_values": len(values),
                    "null_values": int(data[column].isna().sum()),
                    "unique_values": int(data[column].nunique()),
                    "uniqueness_ratio": (
                        round(data[column].nunique() / len(values), 4)
                        if len(values) > 0 else 0
                    ),
                    "sample_values": sample.tolist(),
                    "possible_identifier": (
                        len(values) > 0
                        and data[column].nunique() == len(values)
                    ),
                })

            return results

        except Exception as exc:
            raise DetectionError(
                f"Column analysis failed: {exc}"
            ) from exc

    def get_column_profile(
        self,
        data: pd.DataFrame,
        column: str,
    ) -> dict[str, Any]:

        if column not in data.columns:
            raise DetectionError(
                f"Column not found: {column}"
            )

        series = data[column]

        return {
            "column": column,
            "dtype": str(series.dtype),
            "null_count": int(series.isna().sum()),
            "unique_count": int(series.nunique()),
            "total_count": len(series),
            "unique_ratio": (
                round(series.nunique() / len(series), 4)
                if len(series) else 0
            ),
        }