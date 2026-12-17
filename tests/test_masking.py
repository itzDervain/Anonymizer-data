import pytest
from protection.masking import Masking

class TestMasking:
    def test_mask_value(self):
        result = Masking.mask_value(
            "123456789",
            visible_start=2,
            visible_end=2,
        )
        assert result == "12*****89"

    def test_mask_email(self):
        result = Masking().mask_email(
            "alice@example.com"
        )
        assert result == "a****@example.com"

    def test_mask_phone(self):
        result = Masking().mask_phone(
            "0612345678"
        )
        assert result == "******5678"

    def test_mask_empty_value(self):
        result = Masking.mask_value("")
        assert result == ""

    def test_mask_dataframe(self):
        import pandas as pd

        data = pd.DataFrame({
            "email": ["alice@example.com"]
        })

        result = Masking().mask_dataframe(
            data,
            ["email"],
        )

        assert result.at[0, "email"] != "alice@example.com"
        assert data.at[0, "email"] == "alice@example.com"