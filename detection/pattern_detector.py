import re
from typing import Any
from core.exceptions import DetectionError

class PatternDetector:
    PATTERNS = {
        "EMAIL_ADDRESS": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
        "PHONE_NUMBER": r"(?<!\w)(?:\+?\d[\d\s().-]{6,}\d)(?!\w)",
        "IBAN_CODE": r"\b[A-Z]{2}\d{2}[A-Z0-9]{11,30}\b",
        "CREDIT_CARD": r"\b(?:\d[ -]*?){13,19}\b",
        "IP_ADDRESS": r"\b(?:\d{1,3}\.){3}\d{1,3}\b",
        "POSTAL_CODE": r"\b\d{5}\b",
        "DATE_NUMERIC": r"\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b",
        "URL": r"https?://[^\s]+",
    }

    def detect(self, text: str) -> list[dict[str, Any]]:
        if not isinstance(text, str):
            raise DetectionError(
                "Pattern detection requires a string."
            )

        findings = []
        try:
            for entity_type, pattern in self.PATTERNS.items():
                for match in re.finditer(
                    pattern,
                    text,
                    re.IGNORECASE,
                ):

                    findings.append({
                        "entity_type": entity_type,
                        "start": match.start(),
                        "end": match.end(),
                        "value": match.group(),
                        "score": 1.0,
                        "source": "pattern_detector",
                    })

            findings.sort(
                key=lambda item: (
                    item["start"],
                    item["end"]
                )
            )

            return findings

        except Exception as exc:
            raise DetectionError(
                f"Pattern detection failed: {exc}"
            ) from exc

    def detect_dataframe(
        self,
        data,
    ) -> list[dict[str, Any]]:

        import pandas as pd

        if not isinstance(data, pd.DataFrame):
            raise DetectionError(
                "Expected a pandas DataFrame."
            )

        findings = []

        for column in data.columns:
            for index, value in data[column].items():
                if not isinstance(value, str):
                    continue

                results = self.detect(value)
                for result in results:
                    finding = result.copy()
                    finding["column"] = column
                    finding["row"] = index

                    findings.append(finding)
        return findings