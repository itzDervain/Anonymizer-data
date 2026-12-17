from typing import Any
from core.constants import SensitivityLevel
from core.exceptions import DetectionError

class DataClassifier:
    CLASSIFICATION_RULES = {
        "PERSON": {
            "sensitivity": SensitivityLevel.HIGH,
            "category": "personal",
        },
        "PERSON_NAME": {
            "sensitivity": SensitivityLevel.HIGH,
            "category": "personal",
        },
        "EMAIL_ADDRESS": {
            "sensitivity": SensitivityLevel.HIGH,
            "category": "contact",
        },
        "PHONE_NUMBER": {
            "sensitivity": SensitivityLevel.HIGH,
            "category": "contact",
        },
        "LOCATION": {
            "sensitivity": SensitivityLevel.MEDIUM,
            "category": "geographical",
        },
        "ADDRESS": {
            "sensitivity": SensitivityLevel.HIGH,
            "category": "geographical",
        },
        "IBAN_CODE": {
            "sensitivity": SensitivityLevel.CRITICAL,
            "category": "financial",
        },
        "CREDIT_CARD": {
            "sensitivity": SensitivityLevel.CRITICAL,
            "category": "financial",
        },
        "US_SSN": {
            "sensitivity": SensitivityLevel.CRITICAL,
            "category": "identifier",
        },
        "DATE_TIME": {
            "sensitivity": SensitivityLevel.MEDIUM,
            "category": "temporal",
        },
        "NRP": {
            "sensitivity": SensitivityLevel.HIGH,
            "category": "personal",
        },
        "MEDICAL_LICENSE": {
            "sensitivity": SensitivityLevel.CRITICAL,
            "category": "medical",
        },
        "IP_ADDRESS": {
            "sensitivity": SensitivityLevel.MEDIUM,
            "category": "technical",
        },
        "URL": {
            "sensitivity": SensitivityLevel.LOW,
            "category": "technical",
        },
    }

    DEFAULT_CLASSIFICATION = {
        "sensitivity": SensitivityLevel.MEDIUM,
        "category": "unclassified",
    }

    def classify(
        self,
        findings: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:

        if not isinstance(findings, list):
            raise DetectionError(
                "Findings must be provided as a list."
            )

        classified = []
        try:
            for finding in findings:
                if not isinstance(finding, dict):
                    raise DetectionError(
                        "Invalid detection result."
                    )

                entity_type = finding.get("entity_type")
                if not entity_type:
                    raise DetectionError(
                        "Detection result has no entity type."
                    )

                rules = self.CLASSIFICATION_RULES.get(
                    entity_type,
                    self.DEFAULT_CLASSIFICATION,
                )

                result = finding.copy()

                result["category"] = rules["category"]
                result["sensitivity"] = rules["sensitivity"].value

                classified.append(result)
            return classified

        except DetectionError:
            raise

        except Exception as exc:
            raise DetectionError(
                f"Data classification failed: {exc}"
            ) from exc

    @classmethod
    def get_classification(
        cls,
        entity_type: str,
    ) -> dict[str, str]:

        rules = cls.CLASSIFICATION_RULES.get(
            entity_type,
            cls.DEFAULT_CLASSIFICATION,
        )

        return {
            "category": rules["category"],
            "sensitivity": rules["sensitivity"].value,
        }