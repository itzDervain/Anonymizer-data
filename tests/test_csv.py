import pandas as pd
import pytest

from pathlib import Path

from data_handlers.csv_handler import CSVHandler
from core.exceptions import FileProcessingError


class TestCSVHandler:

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

    @pytest.fixture
    def csv_file(self, tmp_path, sample_dataframe):

        path = tmp_path / "sample.csv"

        sample_dataframe.to_csv(
            path,
            index=False,
            encoding="utf-8",
        )

        return path

    def test_read_csv(self, csv_file):

        result = CSVHandler().read(csv_file)

        assert isinstance(result, pd.DataFrame)
        assert len(result) == 2

    def test_csv_columns(self, csv_file):

        result = CSVHandler().read(csv_file)

        assert list(result.columns) == [
            "name",
            "age",
            "email",
        ]

    def test_write_csv(
        self,
        tmp_path,
        sample_dataframe,
    ):

        path = tmp_path / "output.csv"

        CSVHandler().write(
            sample_dataframe,
            path,
        )

        assert path.exists()

        result = pd.read_csv(path)

        pd.testing.assert_frame_equal(
            result,
            sample_dataframe,
        )

    def test_read_nonexistent_csv(self, tmp_path):

        path = tmp_path / "missing.csv"

        with pytest.raises(Exception):
            CSVHandler().read(path)

    def test_invalid_dataframe_write(self, tmp_path):

        path = tmp_path / "invalid.csv"

        with pytest.raises(Exception):
            CSVHandler().write(
                "invalid data",
                path,
            )