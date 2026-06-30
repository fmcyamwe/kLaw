"""FastAPI application entry point."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

logger = logging.getLogger(__name__)
from fastapi.middleware.cors import CORSMiddleware

from app import __version__
from app.config import settings
from app.database import db
from app.pdf import close_pdf_renderer, init_pdf_renderer
from app.routers import config_router, health_router, documents_router
##, conversations_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    await init_pdf_renderer()
    yield
    # Shutdown - wrap each cleanup in try-except to ensure all resources are released
    try:
        await close_pdf_renderer()
    except Exception as e:
        logger.error(f"Error closing PDF renderer: {e}")

    try:
        db.close()
    except Exception as e:
        logger.error(f"Error closing database: {e}")


app = FastAPI(
    title="KLaw backend API",
    description="AI-powered law documents generation",
    version=__version__,
    lifespan=lifespan,
)

#print("\n 🤖 MAIN \n\n", settings.effective_cors_origins, "\neuh\n",settings.cors_origins)

# CORS middleware - origins configurable via CORS_ORIGINS env var...smdh so much time wasted!!
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins, #or ["*"] >>even better actually!!
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health_router, prefix="/api/v1")
app.include_router(config_router, prefix="/api/v1")
#app.include_router(enrichment_router, prefix="/api/v1")
app.include_router(documents_router, prefix="/api/v1")
#app.include_router(conversations_router, prefix="/api/v1")


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": "KLaw backend API",
        "version": __version__,
        "docs": "/docs",
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=True,
    )
