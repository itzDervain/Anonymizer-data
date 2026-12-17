import pytest
import pandas as pd

from data_handlers.dataframe_handler import DataFrameHandler
from core.exceptions import DataValidationError


class TestDataFrameHandler:

    @pytest.fixture
    def sample_dataframe(self):

        return pd.DataFrame({
            "name": ["Alice", "Bob", "Charlie"],
            "age": [25, 30, 35],
            "email": [
                "alice@example.com",
                "bob@example.com",
                "charlie@example.com",
            ],
        })

    def test_dataframe_creation(self, sample_dataframe):

        assert isinstance(sample_dataframe, pd.DataFrame)
        assert len(sample_dataframe) == 3
        assert len(sample_dataframe.columns) == 3

    def test_dataframe_columns(self, sample_dataframe):

        assert list(sample_dataframe.columns) == [
            "name",
            "age",
            "email",
        ]

    def test_dataframe_values(self, sample_dataframe):

        assert sample_dataframe.iloc[0]["name"] == "Alice"
        assert sample_dataframe.iloc[1]["age"] == 30

    def test_dataframe_copy(self, sample_dataframe):

        copied = sample_dataframe.copy(deep=True)

        copied.loc[0, "name"] = "Modified"

        assert sample_dataframe.loc[0, "name"] == "Alice"

    def test_empty_dataframe(self):

        data = pd.DataFrame()

        assert data.empty

    def test_dataframe_with_missing_values(self):

        data = pd.DataFrame({
            "name": ["Alice", None],
            "age": [25, None],
        })

        assert data["name"].isna().sum() == 1
        assert data["age"].isna().sum() == 1