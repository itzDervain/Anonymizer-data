import pandas as pd
import pytest

from data_handlers.json_handler import JSONHandler


class TestJSONHandler:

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

    def test_write_json(self, tmp_path, sample_dataframe):

        path = tmp_path / "sample.json"

        handler = JSONHandler()
        handler.write(sample_dataframe, path)

        assert path.exists()

    def test_read_json(self, tmp_path, sample_dataframe):

        path = tmp_path / "sample.json"

        handler = JSONHandler()
        handler.write(sample_dataframe, path)

        result = handler.read(path)

        assert isinstance(result, pd.DataFrame)

        pd.testing.assert_frame_equal(
            result,
            sample_dataframe,
        )

    def test_json_columns(self, tmp_path, sample_dataframe):

        path = tmp_path / "sample.json"

        handler = JSONHandler()
        handler.write(sample_dataframe, path)

        result = handler.read(path)

        assert list(result.columns) == [
            "name",
            "age",
            "email",
        ]

    def test_read_missing_file(self, tmp_path):

        handler = JSONHandler()

        with pytest.raises(Exception):
            handler.read(tmp_path / "missing.json")