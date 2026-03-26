"""
Core Analysis Service

Main pipeline: Detection → Log Analysis → Risk → Policy → AI Insights
"""

import asyncio
import time
import logging
from datetime import datetime
from typing import Optional

from ..processing.detectors.regex import RegexDetector, Finding
from ..processing.analyzers.log_analyzer import LogAnalyzer
from ..processing.scorers.risk_scorer import RiskScorer
from ..processing.policies.masker import PolicyEngine
from ..parsers.document import DocumentParser
from ..ai.provider import AIProviderManager
from ..api.schemas import AnalysisResponse, AnalysisMetadata, Finding as FindingModel, LogAnomaly as AnomalyModel
from ..core.config import settings
from ..core.exceptions import FileParseError

logger = logging.getLogger(__name__)


class AnalysisService:
    """Orchestrates the analysis pipeline."""

    def __init__(self, ai_manager: AIProviderManager):
        self.detector = RegexDetector()
        self.log_analyzer = LogAnalyzer()
        self.risk_scorer = RiskScorer()
        self.policy_engine = PolicyEngine()
        self.parser = DocumentParser()
        self.ai_manager = ai_manager

    async def analyze(
        self,
        content: str,
        input_type: str = "text",
        filename: Optional[str] = None,
        mask_output: bool = False,
        use_ai: bool = True,
        block_on_critical: bool = True,
        enable_log_analysis: bool = True,
    ) -> AnalysisResponse:
        """
        Execute full analysis pipeline.
        
        Pipeline:
        1. Parse content
        2. Detect sensitive data
        3. Analyze logs for anomalies
        4. Calculate risk score
        5. Apply policies (masking)
        6. Generate AI insights
        7. Return unified response
        """
        start_time = time.time()
        input_size = len(content.encode("utf-8"))

        try:
            # ─── Step 1: Parse ────────────────────────────────────────
            logger.info(f"Analyzing {input_type} content ({input_size} bytes)")
            parsed_content, detected_type = self.parser.parse(content, filename, input_type)

            # ─── Step 2: Detect Sensitive Data ────────────────────────
            logger.info("Running detection engine...")
            findings: list[Finding] = self.detector.detect(parsed_content)
            findings_dicts = [f.to_dict() for f in findings]

            # ─── Step 3: Log Analysis ─────────────────────────────────
            anomalies = []
            if enable_log_analysis or detected_type == "log":
                logger.info("Running log analyzer...")
                detected_anomalies = self.log_analyzer.analyze(parsed_content)
                anomalies = [a.to_dict() for a in detected_anomalies]

            # ─── Step 4: Risk Scoring ─────────────────────────────────
            logger.info("Calculating risk score...")
            risk_score = self.risk_scorer.calculate(findings_dicts, anomalies)
            risk_level = self.risk_scorer.get_risk_level(risk_score)

            # ─── Step 5: Policy Enforcement ────────────────────────────
            masked_content = None
            findings_with_masked = findings_dicts.copy()

            if mask_output:
                logger.info("Applying masking policies...")
                masked_content = self.policy_engine.mask_content(parsed_content, findings_dicts)
                
                # Add masked values to findings
                for finding in findings_with_masked:
                    finding["masked_value"] = self.policy_engine.mask_by_type(
                        finding.get("value", ""),
                        finding.get("finding_type", "")
                    )

            # ─── Step 6: AI Insights ──────────────────────────────────
            insights_list = []
            recommendations = []
            ai_provider = None

            if use_ai and settings.enable_ai_insights:
                try:
                    logger.info("Generating AI insights...")
                    insights_dict, ai_provider = await self.ai_manager.generate_insights(
                        findings_dicts,
                        anomalies,
                        risk_score,
                        parsed_content[:500],
                    )
                    insights_list = insights_dict.get("insights", [])
                    recommendations = insights_dict.get("recommendations", [])
                except Exception as e:
                    logger.warning(f"AI insights failed: {e}, using defaults")
                    recommendations = ["Review findings manually", "Implement recommended security measures"]

            # ─── Step 7: Build Response ───────────────────────────────
            duration_ms = (time.time() - start_time) * 1000

            # Build summary
            summary = self._build_summary(findings_dicts, anomalies, risk_level)

            # Convert findings to response models
            finding_models = [
                FindingModel(
                    finding_type=f["finding_type"],
                    severity=f["severity"],
                    label=f["label"],
                    value=f.get("value"),
                    context=f.get("context"),
                    line=f.get("line"),
                    column=f.get("column"),
                    masked_value=f.get("masked_value"),
                )
                for f in findings_with_masked[:50]  # Top 50
            ]

            # Convert anomalies
            anomaly_models = [
                AnomalyModel(
                    anomaly_type=a["anomaly_type"],
                    severity=a["severity"],
                    label=a["label"],
                    count=a.get("count", 1),
                    first_occurrence=a.get("first_occurrence"),
                    details=a.get("details", {}),
                )
                for a in anomalies
            ]

            # Metadata
            metadata = AnalysisMetadata(
                timestamp=datetime.utcnow(),
                duration_ms=duration_ms,
                input_size_bytes=input_size,
                input_type=input_type,
                ai_provider=ai_provider,
            )

            return AnalysisResponse(
                summary=summary,
                findings=finding_models,
                anomalies=anomaly_models,
                risk_score=risk_score,
                risk_level=risk_level,
                action=self.risk_scorer.get_action(risk_score),
                insights=insights_list,
                recommendations=recommendations,
                masked_content=masked_content if mask_output else None,
                metadata=metadata,
            )

        except FileParseError as e:
            logger.error(f"Parse error: {e}")
            raise
        except Exception as e:
            logger.error(f"Analysis pipeline error: {e}", exc_info=True)
            raise

    def _build_summary(self, findings: list[dict], anomalies: list[dict], risk_level: str) -> str:
        """Build human-readable summary."""
        finding_count = len(findings)
        anomaly_count = len(anomalies)

        critical = sum(1 for f in findings if f["severity"] == "critical")
        high = sum(1 for f in findings if f["severity"] == "high")

        if finding_count == 0 and anomaly_count == 0:
            return "No sensitive data or anomalies detected. Content appears secure."

        parts = []
        if critical > 0:
            parts.append(f"{critical} CRITICAL finding{'s' if critical != 1 else ''}")
        if high > 0:
            parts.append(f"{high} HIGH finding{'s' if high != 1 else ''}")
        if anomaly_count > 0:
            parts.append(f"{anomaly_count} log anomal{'ies' if anomaly_count != 1 else ''}")

        return f"Analysis detected {', '.join(parts)}. Risk level: {risk_level}. Immediate review recommended."
