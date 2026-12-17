"""Root API v1 router."""

from fastapi import APIRouter

api_router = APIRouter()


@api_router.get("/status", tags=["System"])
def api_status() -> dict[str, str]:
    """Return API v1 status."""
    return {"api_version": "v1", "status": "operational"}
