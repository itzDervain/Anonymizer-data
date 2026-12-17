from typing import Any
import pandas as pd
from presidio_analyzer import AnalyzerEngine
from core.exceptions import DetectionError

class SensitiveDetector:
    def __init__(
        self,
        analyzer: AnalyzerEngine | None = None,
        language: str = "en",
        score_threshold: float = 0.5,
    ):

        self.analyzer = analyzer or AnalyzerEngine()
        self.language = language
        self.score_threshold = score_threshold

    def detect(self, data: pd.DataFrame) -> list[dict[str, Any]]:
        if not isinstance(data, pd.DataFrame):
            raise DetectionError(
                "Detection requires a pandas DataFrame."
            )

        findings = []
        try:
            for column in data.columns:
                for index, value in data[column].items():
                    if not isinstance(value, str) or not value.strip():
                        continue

                    results = self.analyzer.analyze(
                        text=value,
                        language=self.language,
                        score_threshold=self.score_threshold,
                    )

                    for result in results:
                        findings.append({
                            "column": column,
                            "row": index,
                            "entity_type": result.entity_type,
                            "start": result.start,
                            "end": result.end,
                            "value": value[result.start:result.end],
                            "score": result.score,
                        })
            return findings

        except Exception as exc:
            raise DetectionError(
                f"Sensitive data detection failed: {exc}"
            ) from exc

    def detect_value(self, value: str) -> list[dict[str, Any]]:
        if not isinstance(value, str):
            raise DetectionError(
                "Value must be a string."
            )

        try:
            results = self.analyzer.analyze(
                text=value,
                language=self.language,
                score_threshold=self.score_threshold,
            )

            return [
                {
                    "entity_type": result.entity_type,
                    "start": result.start,
                    "end": result.end,
                    "value": value[result.start:result.end],
                    "score": result.score,
                }
                for result in results
            ]

        except Exception as exc:
            raise DetectionError(
                f"Value detection failed: {exc}"
            ) from exc