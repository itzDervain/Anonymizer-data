import pandas as pd
import pytest

from protection.generalization import Generalization
from core.exceptions import ProtectionError


class TestGeneralization:

    def test_generalize_age(self):
        assert Generalization.generalize_age(27) == "20-29"

    def test_generalize_date(self):
        assert Generalization.generalize_date(
            "2025-06-15",
            level="year",
        ) == "2025"

    def test_generalize_date_month(self):
        assert Generalization.generalize_date(
            "2025-06-15",
            level="month",
        ) == "2025-06"

    def test_generalize_postal_code(self):
        assert Generalization.generalize_postal_code(
            "75001",
            visible_digits=2,
        ) == "75***"

    def test_generalize_numeric_range(self):
        assert Generalization.generalize_numeric_range(
            250,
            interval=100,
        ) == "200-300"

    def test_invalid_interval(self):
        with pytest.raises(ProtectionError):
            Generalization.generalize_age(25, interval=0)

    def test_generalize_dataframe(self):

        data = pd.DataFrame({
            "age": [25, 37, 42]
        })

        result = Generalization().generalize_dataframe(
            data,
            {
                "age": {
                    "method": "age",
                    "parameters": {},
                }
            },
        )

        assert result["age"].tolist() == [
            "20-29",
            "30-39",
            "40-49",
        ]