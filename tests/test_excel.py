import pandas as pd
import pytest

from data_handlers.excel_handler import ExcelHandler


class TestExcelHandler:

    @pytest.fixture
    def sample_dataframe(self):
        return pd.DataFrame({
            "name": ["Alice", "Bob"],
            "age": [25, 30],
            "email": [
                "alice@example.com",
                "bob@example.com",
            ],
        })

    def test_write_excel(self, tmp_path, sample_dataframe):

        path = tmp_path / "sample.xlsx"

        handler = ExcelHandler()
        handler.write(sample_dataframe, path)

        assert path.exists()

    def test_read_excel(self, tmp_path, sample_dataframe):

        path = tmp_path / "sample.xlsx"

        handler = ExcelHandler()
        handler.write(sample_dataframe, path)

        result = handler.read(path)

        pd.testing.assert_frame_equal(
            result,
            sample_dataframe,
        )

    def test_excel_columns(self, tmp_path, sample_dataframe):

        path = tmp_path / "sample.xlsx"

        handler = ExcelHandler()
        handler.write(sample_dataframe, path)

        result = handler.read(path)

        assert list(result.columns) == [
            "name",
            "age",
            "email",
        ]

    def test_read_missing_file(self, tmp_path):

        handler = ExcelHandler()

        with pytest.raises(Exception):
            handler.read(tmp_path / "missing.xlsx")