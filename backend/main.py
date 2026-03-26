"""Main FastAPI Application

SISA - AI Secure Data Intelligence Platform
Enterprise-grade detection, analysis, and masking pipeline.
"""

import logging
import sys
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi

# Ensure package is importable
sys.path.insert(0, str(Path(__file__).parent))

from app.core.config import settings
from app.api.routes.analyze import router as analyze_router, set_services
from app.services.analysis import AnalysisService
from app.ai.provider import AIProviderManager

# Logging setup
logging.basicConfig(
    level=settings.log_level,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# ─── App Initialization ──────────────────────────────────────────────

app = FastAPI(
    title=settings.app_name,
    description=settings.app_description,
    version=settings.app_version,
    debug=settings.debug,
)

# ─── CORS Middleware ────────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=settings.cors_credentials,
    allow_methods=settings.cors_methods,
    allow_headers=settings.cors_headers,
)

# ─── Service Initialization ─────────────────────────────────────────

logger.info(f"Initializing SISA V3 {settings.app_version}")

# AI Provider Manager
ai_manager = AIProviderManager(
    gemini_key=settings.gemini_api_key,
    claude_key=settings.anthropic_api_key,
)

# Analysis Service
analysis_service = AnalysisService(ai_manager)

# Inject services into routes
set_services(analysis_service, ai_manager)

# ─── Routers ────────────────────────────────────────────────────────

app.include_router(analyze_router, prefix="/api", tags=["Analysis"])

# ─── Health Check ───────────────────────────────────────────────────

@app.get("/")
async def root():
    """Root endpoint with API info."""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "description": settings.app_description,
        "endpoints": {
            "analyze": "POST /api/analyze",
            "health": "GET /api/health",
            "patterns": "GET /api/patterns",
            "docs": "GET /docs",
        },
    }


@app.get("/health")
async def health():
    """Quick health check."""
    return {"status": "ok"}


# ─── Startup Events ─────────────────────────────────────────────────

@app.on_event("startup")
async def startup():
    """App startup."""
    logger.info(f"Starting {settings.app_name} v{settings.app_version}")
    
    # Check AI providers
    providers = await ai_manager.get_available_providers()
    logger.info(f"AI Providers: {providers}")
    
    if not any(providers.values()):
        logger.warning("No AI providers available, using rule-based fallback")


@app.on_event("shutdown")
async def shutdown():
    """App shutdown."""
    logger.info("Shutting down SISA V3")


# ─── Custom OpenAPI ────────────────────────────────────────────────

def custom_openapi():
    """Custom OpenAPI schema."""
    if app.openapi_schema:
        return app.openapi_schema
    
    openapi_schema = get_openapi(
        title=settings.app_name,
        version=settings.app_version,
        description=settings.app_description,
        routes=app.routes,
    )
    
    openapi_schema["info"]["x-logo"] = {
        "url": "https://example.com/logo.png"
    }
    
    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        app,
        host=settings.host,
        port=settings.port,
        reload=settings.reload,
        log_level=settings.log_level.lower(),
    )
