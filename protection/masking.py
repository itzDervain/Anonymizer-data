from typing import Any
import pandas as pd
from core.exceptions import ProtectionError

class Masking:
    DEFAULT_MASK = "*"

    @staticmethod
    def mask_value(
        value: Any,
        visible_start: int = 0,
        visible_end: int = 0,
        mask_char: str = "*",
    ) -> str:

        if value is None:
            return value

        text = str(value)
        if not mask_char or len(mask_char) != 1:
            raise ProtectionError(
                "Mask character must contain exactly one character."
            )

        if visible_start < 0 or visible_end < 0:
            raise ProtectionError(
                "Visible character counts cannot be negative."
            )

        if visible_start + visible_end >= len(text):
            return mask_char * len(text)

        if visible_end == 0:
            return (
                text[:visible_start]
                + mask_char * (len(text) - visible_start)
            )

        return (
            text[:visible_start]
            + mask_char * (
                len(text) - visible_start - visible_end
            )
            + text[-visible_end:]
        )

    def mask_email(self, email: str) -> str:
        if not isinstance(email, str) or "@" not in email:
            raise ProtectionError("Invalid email address.")

        local, domain = email.rsplit("@", 1)
        if not local or not domain:
            raise ProtectionError("Invalid email address.")

        masked_local = self.mask_value(
            local,
            visible_start=1,
            visible_end=0,
        )

        return f"{masked_local}@{domain}"

    def mask_phone(self, phone: str) -> str:
        if not isinstance(phone, str):
            raise ProtectionError("Invalid phone number.")

        digits = [
            char for char in phone
            if char.isdigit()
        ]

        if len(digits) < 4:
            raise ProtectionError("Phone number is too short.")

        return self.mask_value(
            phone,
            visible_start=0,
            visible_end=4,
        )

    def mask_dataframe(
        self,
        data: pd.DataFrame,
        findings: list[dict],
        mask_char: str = DEFAULT_MASK,
    ) -> pd.DataFrame:

        if not isinstance(data, pd.DataFrame):
            raise ProtectionError("Expected a pandas DataFrame.")

        result = data.copy(deep=True)
        grouped = {}

        for finding in findings:
            column = finding.get("column")
            row = finding.get("row")

            if column not in result.columns:
                continue

            if row not in result.index:
                continue

            grouped.setdefault(
                (column, row),
                []
            ).append(finding)

        for (column, row), cell_findings in grouped.items():
            value = result.at[row, column]
            if not isinstance(value, str):
                continue

            masked = value

            for finding in sorted(
                cell_findings,
                key=lambda item: item["start"],
                reverse=True,
            ):

                start = finding.get("start")
                end = finding.get("end")

                if (
                    not isinstance(start, int)
                    or not isinstance(end, int)
                    or start < 0
                    or end > len(value)
                    or start >= end
                ):
                    continue

                masked = (
                    masked[:start]
                    + mask_char * (end - start)
                    + masked[end:]
                )

            result.at[row, column] = masked
        return result