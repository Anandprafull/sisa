"""
Policy & Masking Engine

Applies masking and blocking policies based on rules and risk level.
"""

import re
from typing import Optional
import logging

from ...core.constants import MASKING_PROFILES

logger = logging.getLogger(__name__)


class PolicyEngine:
    """Applies masking and blocking policies to sensitive data."""

    def __init__(self):
        self.masking_profiles = MASKING_PROFILES

    def mask_content(self, content: str, findings: list[dict]) -> str:
        """
        Mask sensitive data in content.
        
        Args:
            content: Original content
            findings: List of detected findings with location info
            
        Returns:
            Masked content
        """
        masked = content
        lines = content.split("\n")

        # Sort findings by line (descending) to avoid offset issues
        sorted_findings = sorted(
            findings,
            key=lambda f: (f.get("line", 0), f.get("column", 0)),
            reverse=True
        )

        for finding in sorted_findings:
            line_num = finding.get("line")
            value = finding.get("value")
            finding_type = finding.get("finding_type")

            if not (line_num and value):
                continue

            # Get masking profile
            mask_func = self.masking_profiles.get(
                finding_type,
                lambda v: "*" * len(v)  # Default: mask all chars
            )

            try:
                masked_value = mask_func(value)
                
                # Replace in content (case-sensitive to preserve structure)
                masked = masked.replace(value, masked_value, 1)
            except Exception as e:
                logger.warning(f"Masking error for {finding_type}: {e}")

        return masked

    def should_block(self, risk_level: str, block_critical: bool = True) -> bool:
        """
        Determine if content should be blocked.
        
        Args:
            risk_level: CRITICAL | HIGH | MEDIUM | LOW | SAFE
            block_critical: Whether to block critical risk
            
        Returns:
            True if should block
        """
        if block_critical and risk_level == "CRITICAL":
            return True

        return False

    def get_masking_profile(self, finding_type: str) -> Optional[callable]:
        """Get masking function for finding type."""
        return self.masking_profiles.get(finding_type)

    def mask_by_type(self, value: str, finding_type: str) -> str:
        """Mask a specific value by finding type."""
        try:
            mask_func = self.masking_profiles.get(
                finding_type,
                lambda v: "*" * min(len(v), 6)
            )
            return mask_func(value)
        except Exception as e:
            logger.warning(f"Error masking {finding_type}: {e}")
            return "*" * min(len(value), 6)
