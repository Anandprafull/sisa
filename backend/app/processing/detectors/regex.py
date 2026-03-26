"""
Regex-Based Sensitive Data Detector

Detects 18+ sensitive data patterns using optimized regex.
Efficient and deterministic (no AI dependency).
"""

import re
from typing import Optional
import logging

from ...core.constants import DETECTION_PATTERNS, MASKING_PROFILES

logger = logging.getLogger(__name__)


class Finding:
    """Represents a detected sensitive data occurrence."""

    def __init__(
        self,
        finding_type: str,
        value: str,
        severity: str,
        label: str,
        line: Optional[int] = None,
        column: Optional[int] = None,
        context: Optional[str] = None,
    ):
        self.finding_type = finding_type
        self.value = value
        self.severity = severity
        self.label = label
        self.line = line
        self.column = column
        self.context = context

    def to_dict(self) -> dict:
        """Convert to serializable dict."""
        return {
            "finding_type": self.finding_type,
            "value": self.value,
            "severity": self.severity,
            "label": self.label,
            "line": self.line,
            "column": self.column,
            "context": self.context,
        }


class RegexDetector:
    """Detects sensitive data using regex patterns."""

    def __init__(self):
        self.patterns = DETECTION_PATTERNS
        self.findings: list[Finding] = []

    def detect(self, content: str) -> list[Finding]:
        """Scan content for all sensitive data patterns."""
        self.findings = []
        lines = content.split("\n")

        for line_num, line in enumerate(lines, 1):
            for pattern_name, pattern_config in self.patterns.items():
                regex = pattern_config["regex"]
                matches = list(re.finditer(regex, line, re.IGNORECASE))

                if matches:
                    for match in matches:
                        finding = Finding(
                            finding_type=pattern_name,
                            value=match.group(0),
                            severity=pattern_config["risk"],
                            label=pattern_config["label"],
                            line=line_num,
                            column=match.start() + 1,
                            context=line.strip()[:100],
                        )
                        self.findings.append(finding)

        # Deduplicate
        return self._deduplicate()

    def _deduplicate(self) -> list[Finding]:
        """Remove duplicate findings on same line."""
        seen = set()
        unique = []

        for finding in self.findings:
            key = (finding.finding_type, finding.line, finding.value)
            if key not in seen:
                seen.add(key)
                unique.append(finding)

        return unique

    def get_findings_by_severity(self) -> dict[str, list[Finding]]:
        """Group findings by severity level."""
        grouped = {
            "critical": [],
            "high": [],
            "medium": [],
            "low": [],
        }

        for finding in self.findings:
            severity = finding.severity.lower()
            if severity in grouped:
                grouped[severity].append(finding)

        return grouped

    def get_summary(self) -> dict:
        """Get summary statistics."""
        by_severity = self.get_findings_by_severity()
        by_type = {}

        for finding in self.findings:
            t = finding.finding_type
            by_type[t] = by_type.get(t, 0) + 1

        return {
            "total_findings": len(self.findings),
            "by_severity": {k: len(v) for k, v in by_severity.items()},
            "by_type": by_type,
        }
