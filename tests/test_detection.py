import pandas as pd
import pytest
from detection.pattern_detector import PatternDetector
from detection.column_analyzer import ColumnAnalyzer
from detection.risk_analyzer import RiskAnalyzer
from core.exceptions import DetectionError

class TestDetection:
    @pytest.fixture
    def sample_dataframe(self):
        return pd.DataFrame({
            "name": ["Alice", "Bob"],
            "email": [
                "alice@example.com",
                "bob@example.com",
            ],
            "phone": [
                "+33612345678",
                "+33698765432",
            ],
        })

    def test_detect_email(self):
        detector = PatternDetector()

        results = detector.detect(
            "Contact: alice@example.com"
        )

        assert any(
            item["entity_type"] == "EMAIL_ADDRESS"
            for item in results
        )

    def test_detect_phone(self):
        detector = PatternDetector()

        results = detector.detect(
            "Phone: +33612345678"
        )

        assert any(
            item["entity_type"] == "PHONE_NUMBER"
            for item in results
        )

    def test_detect_dataframe(self, sample_dataframe):
        detector = PatternDetector()

        results = detector.detect_dataframe(
            sample_dataframe
        )

        assert len(results) > 0

    def test_column_analysis(self, sample_dataframe):

        analyzer = ColumnAnalyzer()

        results = analyzer.analyze(
            sample_dataframe
        )

        assert len(results) == 3

    def test_invalid_column_analysis(self):

        analyzer = ColumnAnalyzer()

        with pytest.raises(DetectionError):
            analyzer.analyze("invalid")

    def test_risk_analysis(self):

        analyzer = RiskAnalyzer()

        findings = [
            {"sensitivity": "high"},
            {"sensitivity": "critical"},
        ]

        result = analyzer.analyze(findings)

        assert result["total_findings"] == 2
        assert result["risk_level"] == "critical"