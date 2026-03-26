"""
API Routes

Main endpoints: /analyze, /health, /patterns
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import Optional
import logging

from ..schemas import (
    AnalyzeRequest,
    AnalysisResponse,
    HealthResponse,
    PatternResponse,
)
from ...services.analysis import AnalysisService
from ...core.config import settings
from ...core.constants import DETECTION_PATTERNS

logger = logging.getLogger(__name__)

router = APIRouter()

# Service instances (will be injected via dependency)
analysis_service: Optional[AnalysisService] = None
ai_manager = None


def set_services(service: AnalysisService, ai_mgr):
    """Dependency injection for services."""
    global analysis_service, ai_manager
    analysis_service = service
    ai_manager = ai_mgr


# ─── Analysis Endpoints ──────────────────────────────────────────────

@router.post("/analyze", response_model=AnalysisResponse)
async def analyze(request: AnalyzeRequest):
    """
    Analyze content for sensitive data and security issues.
    
    Request body:
    {
        "input_type": "text | file | sql | chat | log",
        "content": "raw content or base64",
        "filename": "optional filename",
        "options": {
            "mask_output": false,
            "use_ai": true,
            "block_on_critical": true,
            "enable_log_analysis": true
        }
    }
    
    Response:
    {
        "summary": "...",
        "findings": [...],
        "anomalies": [...],
        "risk_score": 75,
        "risk_level": "HIGH",
        "action": "MASK_REVIEW",
        "insights": [...],
        "recommendations": [...],
        "masked_content": "...",
        "metadata": {...}
    }
    """
    if not analysis_service:
        raise HTTPException(status_code=500, detail="Analysis service not initialized")

    try:
        logger.info(f"Analyze request: type={request.input_type}, size={len(request.content)}")

        response = await analysis_service.analyze(
            content=request.content,
            input_type=request.input_type,
            filename=request.filename,
            mask_output=request.options.mask_output,
            use_ai=request.options.use_ai,
            block_on_critical=request.options.block_on_critical,
            enable_log_analysis=request.options.enable_log_analysis,
        )

        return response

    except Exception as e:
        logger.error(f"Analysis failed: {e}", exc_info=True)
        raise HTTPException(status_code=400, detail=str(e))


# ─── Health & Status ────────────────────────────────────────────────

@router.get("/health", response_model=HealthResponse)
async def health():
    """Check system health and AI provider status."""
    if not ai_manager:
        raise HTTPException(status_code=500, detail="System not initialized")

    providers = await ai_manager.get_available_providers()

    status = "ok" if any(providers.values()) else "degraded"

    return HealthResponse(
        status=status,
        version=settings.app_version,
        ai_providers=providers,
        message="System operational" if status == "ok" else "Some providers unavailable",
    )


@router.get("/patterns", response_model=PatternResponse)
async def get_patterns():
    """Get available detection patterns."""
    categories = {}

    for pattern_name, pattern_config in DETECTION_PATTERNS.items():
        category = pattern_config.get("category", "other")
        if category not in categories:
            categories[category] = []
        categories[category].append(pattern_name)

    return PatternResponse(
        total=len(DETECTION_PATTERNS),
        categories=categories,
        version="3.0.0",
    )


# ─── Info ────────────────────────────────────────────────────────────

@router.get("/")
async def root():
    """API root endpoint."""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "description": settings.app_description,
        "endpoints": {
            "analyze": "POST /api/analyze",
            "health": "GET /api/health",
            "patterns": "GET /api/patterns",
            "docs": "GET /docs",
            "openapi": "GET /openapi.json",
        },
    }
