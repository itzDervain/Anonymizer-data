import json
from pathlib import Path
from typing import Any
import pandas as pd
from core.constants import SESSION_METADATA_FIELD
from core.exceptions import MetadataError

class MetadataHandler:
    CSV_MARKER = "# AI_DATA_GUARD_METADATA:"
    EXCEL_METADATA_SHEET = "_AI_DATA_GUARD"

    @classmethod
    def embed(
        cls,
        data: Any,
        data_format: str,
        session_id: str,
    ) -> Any:

        if not session_id:
            raise MetadataError("Session ID cannot be empty.")

        metadata = {
            "session_id": session_id,
            "version": 1,
        }

        if data_format == "dataframe":
            if not isinstance(data, pd.DataFrame):
                raise MetadataError("Expected a DataFrame.")

            result = data.copy(deep=True)
            result.attrs[SESSION_METADATA_FIELD] = metadata
            return result

        if data_format == "json":
            if isinstance(data, dict):
                if SESSION_METADATA_FIELD in data:
                    raise MetadataError("Reserved metadata field already exists.")

                result = data.copy()
                result[SESSION_METADATA_FIELD] = metadata
                return result

            if isinstance(data, list):
                return {
                    SESSION_METADATA_FIELD: metadata,
                    "data": data,
                }

            raise MetadataError("Invalid JSON structure.")

        if data_format == "csv":
            if not isinstance(data, pd.DataFrame):
                raise MetadataError("Expected a DataFrame for CSV.")

            result = data.copy(deep=True)
            result.attrs[SESSION_METADATA_FIELD] = metadata
            return result

        if data_format == "xlsx":
            if not isinstance(data, pd.DataFrame):
                raise MetadataError("Expected a DataFrame for Excel.")

            result = data.copy(deep=True)
            result.attrs[SESSION_METADATA_FIELD] = metadata
            return result

        raise MetadataError(
            f"Unsupported format: {data_format}"
        )

    @classmethod
    def extract(
        cls,
        data: Any,
        data_format: str,
    ) -> tuple[Any, str]:

        if data_format == "dataframe":
            if not isinstance(data, pd.DataFrame):
                raise MetadataError("Expected a DataFrame.")

            metadata = data.attrs.get(SESSION_METADATA_FIELD)
            if not metadata:
                raise MetadataError("Session metadata not found.")

            session_id = metadata.get("session_id")
            if not session_id:
                raise MetadataError("Invalid session metadata.")

            result = data.copy(deep=True)
            result.attrs.pop(SESSION_METADATA_FIELD, None)

            return result, session_id

        if data_format == "json":
            if not isinstance(data, dict):
                raise MetadataError("Invalid JSON structure.")

            result = data.copy()
            metadata = result.pop(SESSION_METADATA_FIELD, None)
            if not metadata:
                raise MetadataError("Session metadata not found.")

            session_id = metadata.get("session_id")
            if not session_id:
                raise MetadataError("Invalid session metadata.")

            if set(result.keys()) == {"data"}:
                result = result["data"]

            return result, session_id

        if data_format in ("csv", "xlsx"):
            if not isinstance(data, pd.DataFrame):
                raise MetadataError("Expected a DataFrame.")

            metadata = data.attrs.get(SESSION_METADATA_FIELD)
            if not metadata:
                raise MetadataError("Session metadata not found.")

            session_id = metadata.get("session_id")
            if not session_id:
                raise MetadataError("Invalid session metadata.")

            result = data.copy(deep=True)
            result.attrs.pop(SESSION_METADATA_FIELD, None)

            return result, session_id

        raise MetadataError(
            f"Unsupported format: {data_format}"
        )

    @classmethod
    def save_csv(
        cls,
        data: pd.DataFrame,
        destination: str | Path,
        session_id: str,
    ) -> Path:

        path = Path(destination)
        path.parent.mkdir(parents=True, exist_ok=True)

        metadata = {
            "session_id": session_id,
            "version": 1,
        }

        metadata_line = (
            cls.CSV_MARKER
            + json.dumps(metadata, separators=(",", ":"))
        )

        with open(path, "w", encoding="utf-8", newline="") as file:
            file.write(metadata_line + "\n")
            data.to_csv(file, index=False)

        return path

    @classmethod
    def load_csv(
        cls,
        source: str | Path,
    ) -> tuple[pd.DataFrame, str]:

        path = Path(source)
        try:
            with open(path, "r", encoding="utf-8-sig") as file:
                first_line = file.readline().strip()

            if not first_line.startswith(cls.CSV_MARKER):
                raise MetadataError("CSV metadata not found.")

            metadata_content = first_line[len(cls.CSV_MARKER):]
            metadata = json.loads(metadata_content)

            session_id = metadata.get("session_id")
            if not session_id:
                raise MetadataError("Invalid CSV metadata.")

            data = pd.read_csv(
                path,
                skiprows=1,
                encoding="utf-8-sig",
            )

            return data, session_id

        except MetadataError:
            raise

        except Exception as exc:
            raise MetadataError(
                f"Unable to read CSV metadata: {exc}"
            ) from exc

    @classmethod
    def save_excel(
        cls,
        data: pd.DataFrame,
        destination: str | Path,
        session_id: str,
        sheet_name: str = "Sheet1",
    ) -> Path:

        path = Path(destination)
        path.parent.mkdir(parents=True, exist_ok=True)

        metadata = pd.DataFrame([
            ["session_id", session_id],
            ["version", 1],
        ])

        try:
            with pd.ExcelWriter(
                path,
                engine="openpyxl",
            ) as writer:

                data.to_excel(
                    writer,
                    sheet_name=sheet_name,
                    index=False,
                )

                metadata.to_excel(
                    writer,
                    sheet_name=cls.EXCEL_METADATA_SHEET,
                    index=False,
                    header=False,
                )

                writer.book[cls.EXCEL_METADATA_SHEET].sheet_state = "hidden"
            return path

        except Exception as exc:
            raise MetadataError(
                f"Unable to save Excel metadata: {exc}"
            ) from exc

    @classmethod
    def load_excel(
        cls,
        source: str | Path,
        sheet_name: str = "Sheet1",
    ) -> tuple[pd.DataFrame, str]:

        path = Path(source)
        try:
            with pd.ExcelFile(path, engine="openpyxl") as workbook:

                if cls.EXCEL_METADATA_SHEET not in workbook.sheet_names:
                    raise MetadataError("Excel metadata not found.")

                metadata_df = pd.read_excel(
                    workbook,
                    sheet_name=cls.EXCEL_METADATA_SHEET,
                    header=None,
                )

                metadata = dict(
                    zip(
                        metadata_df.iloc[:, 0],
                        metadata_df.iloc[:, 1],
                    )
                )

                session_id = metadata.get("session_id")
                if not session_id:
                    raise MetadataError("Invalid Excel metadata.")

                data = pd.read_excel(
                    workbook,
                    sheet_name=sheet_name,
                )

            return data, str(session_id)

        except MetadataError:
            raise

        except Exception as exc:
            raise MetadataError(
                f"Unable to read Excel metadata: {exc}"
            ) from exc
