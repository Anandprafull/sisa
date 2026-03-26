"""
Unit Tests - Risk Scorer
"""

import pytest
from app.processing.scorers.risk_scorer import RiskScorer


@pytest.fixture
def scorer():
    return RiskScorer()


class TestRiskScoring:
    def test_empty_content_score_zero(self, scorer):
        score = scorer.calculate([], [])
        assert score == 0

    def test_critical_findings_increase_score(self, scorer):
        findings = [
            {"severity": "critical", "type": "password"},
            {"severity": "critical", "type": "api_key"},
        ]
        score = scorer.calculate(findings, [])
        assert score > 50

    def test_high_findings_increase_score(self, scorer):
        findings = [
            {"severity": "high", "type": "token"},
            {"severity": "high", "type": "api_key"},
        ]
        score = scorer.calculate(findings, [])
        assert 30 <= score <= 60

    def test_mixed_severity_calculation(self, scorer):
        findings = [
            {"severity": "critical", "type": "password"},
            {"severity": "high", "type": "api_key"},
            {"severity": "low", "type": "email"},
        ]
        score = scorer.calculate(findings, [])
        assert score > 40

    def test_anomalies_contribute_to_score(self, scorer):
        findings = []
        anomalies = [
            {"severity": "high", "count": 5},
            {"severity": "medium", "count": 3},
        ]
        score = scorer.calculate(findings, anomalies)
        assert score > 0


class TestRiskLevelMapping:
    def test_critical_level_assignment(self, scorer):
        scorer.score = 85
        level = scorer.get_risk_level()
        assert level == "CRITICAL"

    def test_high_level_assignment(self, scorer):
        scorer.score = 65
        level = scorer.get_risk_level()
        assert level == "HIGH"

    def test_medium_level_assignment(self, scorer):
        scorer.score = 45
        level = scorer.get_risk_level()
        assert level == "MEDIUM"

    def test_low_level_assignment(self, scorer):
        scorer.score = 25
        level = scorer.get_risk_level()
        assert level == "LOW"

    def test_safe_level_assignment(self, scorer):
        scorer.score = 5
        level = scorer.get_risk_level()
        assert level == "SAFE"


class TestActionMapping:
    def test_critical_action(self, scorer):
        action = scorer.get_action(85)
        assert "BLOCK" in action

    def test_high_action(self, scorer):
        action = scorer.get_action(65)
        assert "MASK" in action
