"""API routers."""

from app.routers.config import router as config_router
from app.routers.health import router as health_router
from app.routers.documents import router as documents_router
#from app.routers.conversations import router as conversations_router

__all__ = [
    "config_router",
    "health_router",
    "documents_router",
    #"conversations_router"
]
