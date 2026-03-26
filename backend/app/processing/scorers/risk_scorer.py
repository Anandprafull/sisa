"""
Risk Scoring Engine

Weighted risk scoring (0-100 scale) based on findings and anomalies.
"""

from typing import Optional
import logging

from ...core.constants import RISK_WEIGHTS

logger = logging.getLogger(__name__)


class RiskScorer:
    """Calculates overall risk score from findings and anomalies."""

    def __init__(self):
        self.weights = RISK_WEIGHTS
        self.score = 0

    def calculate(self, findings: list[dict], anomalies: Optional[list[dict]] = None) -> int:
        """
        Calculate risk score (0-100).
        
        Args:
            findings: List of detected findings
            anomalies: List of log anomalies
            
        Returns:
            Risk score 0-100
        """
        self.score = 0
        anomalies = anomalies or []

        # Count findings by severity
        severity_counts = {
            "critical": 0,
            "high": 0,
            "medium": 0,
            "low": 0,
        }

        for finding in findings:
            severity = finding.get("severity", "low").lower()
            if severity in severity_counts:
                severity_counts[severity] += 1

        # Count anomalies by severity
        for anomaly in anomalies:
            severity = anomaly.get("severity", "low").lower()
            if severity in severity_counts:
                # Use count from anomaly (multiple occurrences)
                severity_counts[severity] += anomaly.get("count", 1)

        # Calculate score
        for severity, count in severity_counts.items():
            if count > 0:
                weight = self.weights[severity]
                # Base score + multiplier for count
                contribution = weight["base"] + (count * weight["multiplier"])
                self.score += contribution

        # Normalize to 0-100 scale
        self.score = min(100, max(0, int(self.score)))

        logger.info(f"Risk score calculated: {self.score} (critical: {severity_counts['critical']}, "
                   f"high: {severity_counts['high']}, medium: {severity_counts['medium']}, "
                   f"low: {severity_counts['low']})")

        return self.score

    def get_risk_level(self, score: Optional[int] = None) -> str:
        """Map score to risk level."""
        score = score if score is not None else self.score

        if score >= 80:
            return "CRITICAL"
        elif score >= 60:
            return "HIGH"
        elif score >= 40:
            return "MEDIUM"
        elif score >= 20:
            return "LOW"
        else:
            return "SAFE"

    def get_action(self, score: Optional[int] = None) -> str:
        """Get recommended action based on risk level."""
        level = self.get_risk_level(score)

        actions = {
            "CRITICAL": "BLOCK_IMMEDIATE - Quarantine content and escalate to security",
            "HIGH": "MASK_REVIEW - Mask sensitive data and review within 24 hours",
            "MEDIUM": "MASK_LOG - Mask sensitive data and log event",
            "LOW": "LOG_MONITOR - Log event and monitor for patterns",
            "SAFE": "APPROVED - No action required",
        }

        return actions.get(level, "UNKNOWN")

    def get_summary(self) -> dict:
        """Get risk assessment summary."""
        level = self.get_risk_level()
        return {
            "risk_score": self.score,
            "risk_level": level,
            "action": self.get_action(),
        }
