from pathlib import Path
from typing import Union
import pandas as pd
import orjson
from core.exceptions import FormatError, ValidationError

class JSONHandler:
    @staticmethod
    def load(
        source: Union[str, Path],
        orient: str = "records",
    ) -> pd.DataFrame:

        path = Path(source)

        if not path.exists():
            raise FormatError(
                f"JSON file not found: {path}"
            )

        if path.suffix.lower() != ".json":
            raise FormatError(
                "Expected a JSON file."
            )

        try:
            with open(path, "rb") as file:
                content = orjson.loads(file.read())

            if isinstance(content, dict):
                content = [content]

            if not isinstance(content, list):
                raise FormatError(
                    "JSON must contain an object or a list of objects."
                )

            if not all(isinstance(item, dict) for item in content):
                raise FormatError(
                    "JSON records must be objects."
                )

            return pd.DataFrame(content)

        except FormatError:
            raise

        except Exception as exc:
            raise FormatError(
                f"Unable to read JSON file: {exc}"
            ) from exc

    @staticmethod
    def save(
        data: pd.DataFrame,
        destination: Union[str, Path],
    ) -> Path:

        if not isinstance(data, pd.DataFrame):
            raise ValidationError(
                "Data must be a pandas DataFrame."
            )

        path = Path(destination)

        if path.suffix.lower() != ".json":
            raise FormatError(
                "Destination must have a .json extension."
            )

        path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        try:
            records = data.to_dict(orient="records")
            with open(path, "wb") as file:
                file.write(
                    orjson.dumps(
                        records,
                        option=orjson.OPT_INDENT_2
                    )
                )

            return path

        except Exception as exc:
            raise FormatError(
                f"Unable to save JSON file: {exc}"
            ) from exc

    @staticmethod
    def validate(data: pd.DataFrame) -> bool:

        if not isinstance(data, pd.DataFrame):
            raise ValidationError(
                "Invalid JSON data."
            )

        if data.columns.duplicated().any():
            raise ValidationError(
                "JSON contains duplicate field names."
            )

        return True