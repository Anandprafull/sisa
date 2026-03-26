"""
Unified Configuration

Centralized settings for SISA V3 using Pydantic v2.
Supports environment-based configuration for multiple deployment contexts.
"""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings from environment variables."""

    # ─── App Metadata ───────────────────────────────────────────────────
    app_name: str = "SISA AI Secure Data Intelligence Platform"
    app_version: str = "3.0.0"
    app_description: str = "AI-powered sensitive data scanner, log analyzer, and risk assessment engine"
    debug: bool = False

    # ─── Server Config ──────────────────────────────────────────────────
    host: str = "0.0.0.0"
    port: int = 8000
    reload: bool = False

    # ─── CORS ───────────────────────────────────────────────────────────
    cors_origins: list[str] = ["*"]
    cors_credentials: bool = True
    cors_methods: list[str] = ["*"]
    cors_headers: list[str] = ["*"]

    # ─── AI Providers (Gemini → Claude → Fallback) ──────────────────────
    gemini_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    gemini_model: str = "gemini-2.0-flash"
    claude_model: str = "claude-3-5-sonnet-20241022"

    # ─── Feature Flags ──────────────────────────────────────────────────
    enable_ai_insights: bool = True
    enable_log_analysis: bool = True
    enable_caching: bool = True
    max_file_size_mb: int = 100

    # ─── Performance ────────────────────────────────────────────────────
    log_chunk_size: int = 10000  # Lines per chunk for large logs
    max_async_workers: int = 4
    request_timeout_seconds: int = 120

    # ─── Masking & Policy ───────────────────────────────────────────────
    default_mask_char: str = "*"
    default_block_critical: bool = True
    risk_threshold_critical: int = 80
    risk_threshold_high: int = 60
    risk_threshold_medium: int = 40

    # ─── Logging ─────────────────────────────────────────────────────────
    log_level: str = "INFO"
    log_format: str = "json"  # "json" or "text"

    class Config:
        env_file = ".env"
        case_sensitive = False


# Single instance
settings = Settings()
