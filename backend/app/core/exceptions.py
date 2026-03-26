"""
Custom Exceptions

Structured error handling for SISA V3.
"""

from typing import Optional, Any


class SISAException(Exception):
    """Base exception for SISA system."""

    def __init__(self, message: str, code: str = "SISA_ERROR", details: Optional[dict[str, Any]] = None):
        self.message = message
        self.code = code
        self.details = details or {}
        super().__init__(self.message)

    def to_dict(self) -> dict:
        return {
            "error": self.code,
            "message": self.message,
            "details": self.details,
        }


class FileParseError(SISAException):
    """Failed to parse file."""

    def __init__(self, filename: str, reason: str):
        super().__init__(
            f"Failed to parse file '{filename}': {reason}",
            code="FILE_PARSE_ERROR",
            details={"filename": filename, "reason": reason}
        )


class AIProviderError(SISAException):
    """AI provider failure (Gemini, Claude, etc)."""

    def __init__(self, provider: str, message: str):
        super().__init__(
            f"{provider} provider error: {message}",
            code="AI_PROVIDER_ERROR",
            details={"provider": provider}
        )


class RiskScoringError(SISAException):
    """Error in risk scoring calculation."""

    def __init__(self, reason: str):
        super().__init__(
            f"Risk scoring failed: {reason}",
            code="RISK_SCORING_ERROR",
        )


class ConfigurationError(SISAException):
    """Configuration validation failed."""

    def __init__(self, setting: str, reason: str):
        super().__init__(
            f"Configuration error for '{setting}': {reason}",
            code="CONFIG_ERROR",
            details={"setting": setting}
        )
