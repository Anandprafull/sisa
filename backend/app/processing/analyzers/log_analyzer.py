"""
Log Analyzer

Advanced log analysis with anomaly detection, IP tracking, and brute-force detection.
"""

import re
from typing import Optional
from collections import defaultdict
import logging

from ...core.constants import LOG_ANOMALIES

logger = logging.getLogger(__name__)


class LogAnomaly:
    """Represents a detected log anomaly."""

    def __init__(
        self,
        anomaly_type: str,
        severity: str,
        label: str,
        count: int = 1,
        first_occurrence: Optional[int] = None,
        details: Optional[dict] = None,
    ):
        self.anomaly_type = anomaly_type
        self.severity = severity
        self.label = label
        self.count = count
        self.first_occurrence = first_occurrence
        self.details = details or {}

    def to_dict(self) -> dict:
        return {
            "anomaly_type": self.anomaly_type,
            "severity": self.severity,
            "label": self.label,
            "count": self.count,
            "first_occurrence": self.first_occurrence,
            "details": self.details,
        }


class LogAnalyzer:
    """Analyzes logs for anomalies, attacks, and suspicious patterns."""

    def __init__(self):
        self.anomalies: list[LogAnomaly] = []
        self.ip_tracking = defaultdict(int)
        self.failed_attempts = defaultdict(list)

    def analyze(self, content: str) -> list[LogAnomaly]:
        """Analyze log content for anomalies."""
        self.anomalies = []
        lines = content.split("\n")

        # ─── Pattern Matching ──────────────────────────────────────────
        for line_num, line in enumerate(lines, 1):
            for anomaly_name, anomaly_config in LOG_ANOMALIES.items():
                pattern = anomaly_config["pattern"]

                if re.search(pattern, line, re.IGNORECASE):
                    # Check if we already have this anomaly
                    existing = next(
                        (a for a in self.anomalies if a.anomaly_type == anomaly_name),
                        None
                    )

                    if existing:
                        existing.count += 1
                    else:
                        anomaly = LogAnomaly(
                            anomaly_type=anomaly_name,
                            severity=anomaly_config["risk"],
                            label=anomaly_config["label"],
                            count=1,
                            first_occurrence=line_num,
                            details={"first_line": line.strip()[:100]},
                        )
                        self.anomalies.append(anomaly)

        # ─── IP Tracking ──────────────────────────────────────────────
        self._track_ips(content)

        # ─── Brute Force Detection ────────────────────────────────────
        self._detect_brute_force(content)

        return self.anomalies

    def _track_ips(self, content: str):
        """Extract and count IP addresses."""
        ip_pattern = r"\b(?:\d{1,3}\.){3}\d{1,3}\b"
        ips = re.findall(ip_pattern, content)

        for ip in ips:
            self.ip_tracking[ip] += 1

        # Flag suspicious high-frequency IPs
        for ip, count in self.ip_tracking.items():
            if count > 50:  # Threshold
                anomaly = LogAnomaly(
                    anomaly_type="suspicious_ip",
                    severity="high",
                    label=f"Suspicious IP Activity",
                    count=count,
                    details={"ip": ip, "request_count": count},
                )
                if not any(a.anomaly_type == "suspicious_ip" and a.details.get("ip") == ip 
                          for a in self.anomalies):
                    self.anomalies.append(anomaly)

    def _detect_brute_force(self, content: str):
        """Detect brute-force attack patterns."""
        failed_auth_pattern = r"(?:failed\s+(?:login|attempt|authentication)|unauthorized|forbidden|invalid\s+(?:token|password))"
        lines = content.split("\n")

        for line_num, line in enumerate(lines, 1):
            if re.search(failed_auth_pattern, line, re.IGNORECASE):
                # Extract IP if present
                ip_match = re.search(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", line)
                ip = ip_match.group(0) if ip_match else "unknown"
                self.failed_attempts[ip].append(line_num)

        # Flag IPs with many failed attempts
        for ip, attempts in self.failed_attempts.items():
            if len(attempts) > 10:  # Threshold
                anomaly = LogAnomaly(
                    anomaly_type="brute_force",
                    severity="high",
                    label="Brute-Force Attack Pattern",
                    count=len(attempts),
                    first_occurrence=attempts[0],
                    details={"ip": ip, "failed_attempts": len(attempts)},
                )
                if not any(a.anomaly_type == "brute_force" and a.details.get("ip") == ip 
                          for a in self.anomalies):
                    self.anomalies.append(anomaly)

    def get_summary(self) -> dict:
        """Get anomaly summary."""
        by_severity = defaultdict(int)
        for anomaly in self.anomalies:
            by_severity[anomaly.severity] += 1

        return {
            "total_anomalies": len(self.anomalies),
            "by_severity": dict(by_severity),
            "high_activity_ips": len([ip for ip, count in self.ip_tracking.items() if count > 50]),
            "suspicious_ips": list(self.ip_tracking.items())[:10],  # Top 10
        }
