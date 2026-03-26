"""
API Response Schemas

Unified request/response models for SISA V3 API.
"""

from pydantic import BaseModel, Field
from typing import Optional, Any
from datetime import datetime


# ─── Request Models ─────────────────────────────────────────────────

class AnalyzeOptions(BaseModel):
    """Options for analysis."""
    mask_output: bool = Field(default=False, description="Mask sensitive data in output")
    use_ai: bool = Field(default=True, description="Use AI for insights")
    block_on_critical: bool = Field(default=True, description="Block/quarantine critical findings")
    enable_log_analysis: bool = Field(default=True, description="Analyze logs for anomalies")


class AnalyzeRequest(BaseModel):
    """Main analysis request."""
    input_type: str = Field(default="text", description="text | file | sql | chat | log")
    content: str = Field(description="Raw content or base64-encoded file")
    filename: Optional[str] = Field(default=None, description="Original filename (for context)")
    options: AnalyzeOptions = Field(default_factory=AnalyzeOptions)


class BatchAnalyzeRequest(BaseModel):
    """Batch analysis request."""
    requests: list[AnalyzeRequest] = Field(description="Multiple analysis requests")
    aggregate: bool = Field(default=False, description="Aggregate results")


# ─── Finding Models ─────────────────────────────────────────────────

class Finding(BaseModel):
    """Detected sensitive data or security issue."""
    finding_type: str = Field(description="Type of finding (email, password, etc)")
    severity: str = Field(description="critical | high | medium | low")
    label: str = Field(description="Human-readable label")
    value: Optional[str] = Field(default=None, description="The detected value (may be masked)")
    context: Optional[str] = Field(default=None, description="Surrounding context")
    line: Optional[int] = Field(default=None, description="Line number (if applicable)")
    column: Optional[int] = Field(default=None, description="Column number (if applicable)")
    masked_value: Optional[str] = Field(default=None, description="Masked version (if masking enabled)")


class LogAnomaly(BaseModel):
    """Detected log anomaly or attack pattern."""
    anomaly_type: str = Field(description="Type of anomaly")
    severity: str = Field(description="critical | high | medium | low")
    label: str = Field(description="Human-readable label")
    count: int = Field(default=1, description="Number of occurrences")
    first_occurrence: Optional[int] = Field(default=None, description="First occurrence line")
    details: dict[str, Any] = Field(default_factory=dict, description="Additional details")


# ─── Analysis Results ────────────────────────────────────────────────

class AnalysisMetadata(BaseModel):
    """Metadata about the analysis."""
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    duration_ms: float = Field(description="Processing time in milliseconds")
    input_size_bytes: int = Field(description="Size of input")
    input_type: str = Field(description="Type of input")
    ai_provider: Optional[str] = Field(default=None, description="AI provider used (gemini, claude, fallback)")


class AnalysisResponse(BaseModel):
    """Complete analysis response."""
    summary: str = Field(description="High-level summary of findings")
    findings: list[Finding] = Field(default_factory=list, description="Detected sensitive data")
    anomalies: list[LogAnomaly] = Field(default_factory=list, description="Log anomalies")
    risk_score: int = Field(description="Overall risk score (0-100)")
    risk_level: str = Field(description="CRITICAL | HIGH | MEDIUM | LOW | SAFE")
    action: str = Field(description="Recommended action")
    insights: list[str] = Field(default_factory=list, description="AI-generated insights")
    recommendations: list[str] = Field(default_factory=list, description="Security recommendations")
    masked_content: Optional[str] = Field(default=None, description="Content with sensitive data masked")
    metadata: AnalysisMetadata = Field(description="Analysis metadata")


class BatchAnalyzeResponse(BaseModel):
    """Batch analysis response."""
    results: list[dict[str, Any]] = Field(description="Individual results")
    aggregate_summary: Optional[str] = Field(default=None, description="Aggregated summary")
    total_findings: int = Field(description="Total findings across batch")
    total_anomalies: int = Field(description="Total anomalies across batch")
    max_risk_score: int = Field(description="Highest risk score in batch")
    processing_time_ms: float = Field(description="Total processing time")


# ─── Health & Status ────────────────────────────────────────────────

class HealthResponse(BaseModel):
    """Health check response."""
    status: str = Field(description="ok | degraded | error")
    version: str = Field(description="API version")
    ai_providers: dict[str, bool] = Field(description="Status of each AI provider")
    message: str = Field(default="System operational")


class PatternResponse(BaseModel):
    """Available detection patterns."""
    total: int = Field(description="Total patterns")
    categories: dict[str, list[str]] = Field(description="Patterns by category")
    version: str = Field(description="Pattern set version")
