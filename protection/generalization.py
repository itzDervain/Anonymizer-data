import re
from typing import Any
import pandas as pd
from core.exceptions import ProtectionError

class Generalization:

    @staticmethod
    def generalize_age(age: Any, interval: int = 10) -> str:
        if interval <= 0:
            raise ProtectionError("Interval must be positive.")

        try:
            age = int(age)
            if age < 0:
                raise ProtectionError("Age cannot be negative.")

            lower = (age // interval) * interval
            upper = lower + interval - 1

            return f"{lower}-{upper}"

        except (ValueError, TypeError) as exc:
            raise ProtectionError("Invalid age value.") from exc

    @staticmethod
    def generalize_date(date: Any, level: str = "month") -> str:
        try:
            parsed = pd.to_datetime(date, errors="raise")

            if level == "year":
                return parsed.strftime("%Y")

            if level == "month":
                return parsed.strftime("%Y-%m")

            if level == "quarter":
                quarter = (parsed.month - 1) // 3 + 1
                return f"{parsed.year}-Q{quarter}"

            raise ProtectionError(
                f"Unsupported date generalization level: {level}"
            )

        except ProtectionError:
            raise

        except Exception as exc:
            raise ProtectionError("Invalid date value.") from exc

    @staticmethod
    def generalize_postal_code(
        postal_code: Any,
        visible_digits: int = 2,
    ) -> str:

        if visible_digits < 0:
            raise ProtectionError(
                "Visible digits cannot be negative."
            )

        value = str(postal_code)
        if not value.isdigit():
            raise ProtectionError("Invalid postal code.")

        if visible_digits >= len(value):
            raise ProtectionError(
                "Visible digits must be fewer than the total digits."
            )

        return value[:visible_digits] + "*" * (
            len(value) - visible_digits
        )

    @staticmethod
    def generalize_numeric_range(
        value: Any,
        interval: int = 100,
    ) -> str:

        if interval <= 0:
            raise ProtectionError("Interval must be positive.")

        try:
            number = float(value)
            lower = int(number // interval) * interval
            upper = lower + interval

            return f"{lower}-{upper}"

        except (ValueError, TypeError) as exc:
            raise ProtectionError(
                "Invalid numeric value."
            ) from exc

    def generalize_dataframe(
        self,
        data: pd.DataFrame,
        column_rules: dict,
    ) -> pd.DataFrame:

        if not isinstance(data, pd.DataFrame):
            raise ProtectionError(
                "Expected a pandas DataFrame."
            )

        result = data.copy(deep=True)

        methods = {
            "age": self.generalize_age,
            "date": self.generalize_date,
            "postal_code": self.generalize_postal_code,
            "numeric_range": self.generalize_numeric_range,
        }

        for column, rule in column_rules.items():
            if column not in result.columns:
                raise ProtectionError(
                    f"Column not found: {column}"
                )

            method_name = rule.get("method")

            if method_name not in methods:
                raise ProtectionError(
                    f"Unknown generalization method: {method_name}"
                )

            method = methods[method_name]
            parameters = rule.get("parameters", {})

            result[column] = result[column].apply(
                lambda value: (
                    value
                    if pd.isna(value)
                    else method(value, **parameters)
                )
            )

        return result