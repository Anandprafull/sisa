"""
AI Provider Abstraction

Plugin-based system for Gemini, Claude, and rule-based fallback.
Unified interface for multi-provider AI insights.
"""

from abc import ABC, abstractmethod
from typing import Optional
import asyncio
import logging

logger = logging.getLogger(__name__)


class AIProvider(ABC):
    """Abstract base for AI providers."""

    @abstractmethod
    async def generate_insights(
        self,
        findings: list[dict],
        anomalies: list[dict],
        risk_score: int,
        content_preview: str,
    ) -> dict:
        """
        Generate AI insights from findings.
        
        Returns:
            {
                "summary": str,
                "insights": list[str],
                "recommendations": list[str],
            }
        """
        pass

    @abstractmethod
    async def is_available(self) -> bool:
        """Check if provider is properly configured."""
        pass

    @abstractmethod
    def get_name(self) -> str:
        """Provider name."""
        pass


class GeminiProvider(AIProvider):
    """Google Generative AI (Gemini) provider."""

    def __init__(self, api_key: Optional[str], model: str = "gemini-2.0-flash"):
        self.api_key = api_key
        self.model = model
        self.available = False
        self.client = None

        if api_key:
            try:
                import google.generativeai as genai
                genai.configure(api_key=api_key)
                self.client = genai
                self.available = True
            except ImportError:
                logger.warning("google-generativeai not installed")
            except Exception as e:
                logger.error(f"Gemini initialization error: {e}")

    async def is_available(self) -> bool:
        return self.available and self.api_key is not None

    def get_name(self) -> str:
        return "gemini"

    async def generate_insights(
        self,
        findings: list[dict],
        anomalies: list[dict],
        risk_score: int,
        content_preview: str,
    ) -> dict:
        """Generate insights using Gemini."""
        if not await self.is_available():
            raise ValueError("Gemini provider not available")

        try:
            # Build prompt
            findings_text = "\n".join(
                [f"- {f.get('label', 'Unknown')}: {f.get('type')} (severity: {f.get('severity')})" 
                 for f in findings[:10]]  # Top 10
            )
            
            anomalies_text = "\n".join(
                [f"- {a.get('label', 'Unknown')}: {a.get('anomaly_type')} (count: {a.get('count')})" 
                 for a in anomalies[:5]]  # Top 5
            )

            prompt = f"""
Analyze these security findings and provide actionable insights:

RISK SCORE: {risk_score}/100

TOP FINDINGS:
{findings_text if findings_text else "None detected"}

LOG ANOMALIES:
{anomalies_text if anomalies_text else "None detected"}

CONTENT PREVIEW:
{content_preview[:500]}...

Provide in this format:
1. Executive Summary (2 sentences)
2. Top 3 Immediate Actions
3. 2-3 Strategic Recommendations
4. Risk Assessment
"""

            # Call Gemini API
            response = self.client.GenerativeModel(self.model).generate_content(prompt)
            response_text = response.text

            # Parse response (simplified)
            lines = response_text.split("\n")
            insights = [line.strip() for line in lines if line.strip() and not line.startswith("#")]

            return {
                "summary": insights[0] if insights else "Analysis complete",
                "insights": insights[:5],
                "recommendations": insights[5:8] if len(insights) > 5 else [],
            }

        except Exception as e:
            logger.error(f"Gemini error: {e}")
            raise


class ClaudeProvider(AIProvider):
    """Anthropic Claude provider."""

    def __init__(self, api_key: Optional[str], model: str = "claude-3-5-sonnet-20241022"):
        self.api_key = api_key
        self.model = model
        self.available = False
        self.client = None

        if api_key:
            try:
                from anthropic import Anthropic
                self.client = Anthropic(api_key=api_key)
                self.available = True
            except ImportError:
                logger.warning("anthropic not installed")
            except Exception as e:
                logger.error(f"Claude initialization error: {e}")

    async def is_available(self) -> bool:
        return self.available and self.api_key is not None

    def get_name(self) -> str:
        return "claude"

    async def generate_insights(
        self,
        findings: list[dict],
        anomalies: list[dict],
        risk_score: int,
        content_preview: str,
    ) -> dict:
        """Generate insights using Claude."""
        if not await self.is_available():
            raise ValueError("Claude provider not available")

        try:
            findings_text = "\n".join(
                [f"- {f.get('label', 'Unknown')}: {f.get('type')} (severity: {f.get('severity')})" 
                 for f in findings[:10]]
            )
            
            anomalies_text = "\n".join(
                [f"- {a.get('label', 'Unknown')}: {a.get('anomaly_type')} (count: {a.get('count')})" 
                 for a in anomalies[:5]]
            )

            prompt = f"""
Analyze these security findings and provide actionable insights:

RISK SCORE: {risk_score}/100

TOP FINDINGS:
{findings_text if findings_text else "None detected"}

LOG ANOMALIES:
{anomalies_text if anomalies_text else "None detected"}

CONTENT PREVIEW:
{content_preview[:500]}...

Provide a structured analysis with executive summary, immediate actions, and recommendations.
"""

            message = self.client.messages.create(
                model=self.model,
                max_tokens=1024,
                messages=[{"role": "user", "content": prompt}]
            )
            
            response_text = message.content[0].text if message.content else ""
            lines = [line.strip() for line in response_text.split("\n") if line.strip()]

            return {
                "summary": lines[0] if lines else "Analysis complete",
                "insights": lines[:5],
                "recommendations": lines[5:8] if len(lines) > 5 else [],
            }

        except Exception as e:
            logger.error(f"Claude error: {e}")
            raise


class FallbackProvider(AIProvider):
    """Rule-based fallback provider (always works)."""

    FALLBACK_RULES = {
        "critical": [
            "CRITICAL: Rotate all exposed credentials immediately",
            "Engage security team for incident response",
            "Review access logs for unauthorized activity",
        ],
        "high": [
            "Review and remediate high-risk exposures",
            "Implement access controls for sensitive systems",
            "Enable monitoring for suspicious activity",
        ],
        "medium": [
            "Schedule security review within 48 hours",
            "Update security policies if needed",
            "Monitor for related incidents",
        ],
        "low": [
            "Monitor for patterns of exposure",
            "Apply data minimization practices",
            "Keep systems updated",
        ],
    }

    async def is_available(self) -> bool:
        return True

    def get_name(self) -> str:
        return "fallback"

    async def generate_insights(
        self,
        findings: list[dict],
        anomalies: list[dict],
        risk_score: int,
        content_preview: str,
    ) -> dict:
        """Generate rule-based insights."""
        # Determine risk level
        if risk_score >= 80:
            level = "critical"
        elif risk_score >= 60:
            level = "high"
        elif risk_score >= 40:
            level = "medium"
        else:
            level = "low"

        # Count findings
        finding_count = len(findings)
        anomaly_count = len(anomalies)

        summary = f"Analysis detected {finding_count} sensitive data findings and {anomaly_count} log anomalies. Risk level: {level.upper()}."

        return {
            "summary": summary,
            "insights": self.FALLBACK_RULES.get(level, []),
            "recommendations": [
                "Review all findings in detail",
                "Implement recommended actions based on severity",
                "Schedule regular security audits",
            ],
        }


class AIProviderManager:
    """Manages multiple AI providers with fallback logic."""

    def __init__(self, gemini_key: Optional[str], claude_key: Optional[str]):
        self.gemini = GeminiProvider(gemini_key)
        self.claude = ClaudeProvider(claude_key)
        self.fallback = FallbackProvider()

    async def generate_insights(
        self,
        findings: list[dict],
        anomalies: list[dict],
        risk_score: int,
        content_preview: str,
    ) -> tuple[dict, str]:
        """
        Generate insights using first available provider.
        
        Returns:
            (insights_dict, provider_name)
        """
        # Try in order: Gemini → Claude → Fallback
        providers = [
            self.gemini,
            self.claude,
            self.fallback,
        ]

        for provider in providers:
            try:
                if await provider.is_available():
                    insights = await provider.generate_insights(
                        findings,
                        anomalies,
                        risk_score,
                        content_preview,
                    )
                    return insights, provider.get_name()
            except Exception as e:
                logger.warning(f"{provider.get_name()} failed: {e}, trying next provider")
                continue

        # Ultimate fallback
        insights = await self.fallback.generate_insights(
            findings,
            anomalies,
            risk_score,
            content_preview,
        )
        return insights, "fallback"

    async def get_available_providers(self) -> dict[str, bool]:
        """Check which providers are available."""
        return {
            "gemini": await self.gemini.is_available(),
            "claude": await self.claude.is_available(),
            "fallback": await self.fallback.is_available(),
        }
