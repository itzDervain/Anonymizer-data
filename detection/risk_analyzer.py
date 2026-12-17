from typing import Any
from core.constants import SensitivityLevel
from core.exceptions import DetectionError

class RiskAnalyzer:
    RISK_WEIGHTS = {
        SensitivityLevel.LOW.value: 1,
        SensitivityLevel.MEDIUM.value: 2,
        SensitivityLevel.HIGH.value: 3,
        SensitivityLevel.CRITICAL.value: 4,
    }

    def analyze(
        self,
        findings: list[dict[str, Any]],
    ) -> dict[str, Any]:

        if not isinstance(findings, list):
            raise DetectionError(
                "Findings must be a list."
            )

        try:
            distribution = {
                level.value: 0
                for level in SensitivityLevel
            }

            total_weight = 0

            for finding in findings:
                sensitivity = finding.get(
                    "sensitivity",
                    SensitivityLevel.MEDIUM.value,
                )

                if sensitivity not in self.RISK_WEIGHTS:
                    sensitivity = SensitivityLevel.MEDIUM.value

                distribution[sensitivity] += 1
                total_weight += self.RISK_WEIGHTS[sensitivity]
            total = len(findings)

            average_risk = (
                round(total_weight / total, 2)
                if total else 0
            )
            if average_risk >= 3.5:
                risk_level = SensitivityLevel.CRITICAL.value

            elif average_risk >= 2.5:
                risk_level = SensitivityLevel.HIGH.value

            elif average_risk >= 1.5:
                risk_level = SensitivityLevel.MEDIUM.value

            else:
                risk_level = SensitivityLevel.LOW.value

            return {
                "total_findings": total,
                "risk_score": average_risk,
                "risk_level": risk_level,
                "distribution": distribution,
                "requires_protection": total > 0,
            }

        except Exception as exc:
            raise DetectionError(
                f"Risk analysis failed: {exc}"
            ) from exc

    def get_recommendation(
        self,
        risk_level: str,
    ) -> str:

        recommendations = {
            "low": "Review the detected information.",
            "medium": "Consider generalization or masking.",
            "high": "Apply pseudonymization.",
            "critical": "Apply strict pseudonymization and encryption.",
        }

        return recommendations.get(
            risk_level,
            "Manual review required."
        )