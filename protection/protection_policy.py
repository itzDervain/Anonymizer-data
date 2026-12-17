from typing import Any
from core.constants import (
    ProtectionMethod,
    SensitivityLevel,
)
from core.exceptions import ProtectionError

class ProtectionPolicy:
    DEFAULT_RULES = {
        "PERSON": ProtectionMethod.TOKENIZATION,
        "PERSON_NAME": ProtectionMethod.TOKENIZATION,
        "EMAIL_ADDRESS": ProtectionMethod.TOKENIZATION,
        "PHONE_NUMBER": ProtectionMethod.TOKENIZATION,
        "IBAN_CODE": ProtectionMethod.TOKENIZATION,
        "CREDIT_CARD": ProtectionMethod.TOKENIZATION,
        "US_SSN": ProtectionMethod.TOKENIZATION,
        "MEDICAL_LICENSE": ProtectionMethod.TOKENIZATION,
        "LOCATION": ProtectionMethod.GENERALIZATION,
        "ADDRESS": ProtectionMethod.GENERALIZATION,
        "DATE_TIME": ProtectionMethod.GENERALIZATION,
        "IP_ADDRESS": ProtectionMethod.MASKING,
        "URL": ProtectionMethod.MASKING,
    }

    SENSITIVITY_RULES = {
        SensitivityLevel.CRITICAL.value:
            ProtectionMethod.TOKENIZATION,

        SensitivityLevel.HIGH.value:
            ProtectionMethod.TOKENIZATION,

        SensitivityLevel.MEDIUM.value:
            ProtectionMethod.MASKING,

        SensitivityLevel.LOW.value:
            ProtectionMethod.PRESERVATION,
    }

    def __init__(self, custom_rules: dict | None = None):
        self.rules = self.DEFAULT_RULES.copy()

        if custom_rules:
            self.rules.update(custom_rules)

    def get_method(
        self,
        entity_type: str,
        sensitivity: str | None = None,
    ) -> ProtectionMethod:

        if entity_type in self.rules:
            return self.rules[entity_type]

        if sensitivity:
            try:
                return self.SENSITIVITY_RULES[sensitivity]
            except KeyError:
                raise ProtectionError(
                    f"Unknown sensitivity level: {sensitivity}"
                )

        return ProtectionMethod.TOKENIZATION

    def build_plan(
        self,
        data: Any,
        findings: list[dict],
    ) -> list[dict]:

        if not isinstance(findings, list):
            raise ProtectionError(
                "Findings must be provided as a list."
            )

        plan = []

        for finding in findings:
            entity_type = finding.get("entity_type")

            if not entity_type:
                raise ProtectionError(
                    "Detection result has no entity type."
                )

            sensitivity = finding.get(
                "sensitivity",
                SensitivityLevel.MEDIUM.value,
            )

            method = self.get_method(
                entity_type,
                sensitivity,
            )

            item = finding.copy()
            item["protection_method"] = method.value

            plan.append(item)
        return plan