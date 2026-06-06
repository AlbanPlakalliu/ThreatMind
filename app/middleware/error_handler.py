from fastapi import Request
from fastapi.responses import JSONResponse
from app.utils.helpers import get_logger, get_timestamp

logger = get_logger(__name__)

async def global_error_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    Global error handler — catches all unhandled exceptions.
    Returns a structured error response instead of crashing.
    """
    logger.error(f"Unhandled error on {request.method} {request.url}: {str(exc)}")

    return JSONResponse(
        status_code=500,
        content={
            "status": "error",
            "message": "An internal server error occurred",
            "detail": str(exc),
            "path": str(request.url),
            "method": request.method,
            "timestamp": get_timestamp()
        }
    )

async def not_found_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handles 404 errors."""
    return JSONResponse(
        status_code=404,
        content={
            "status": "error",
            "message": "Endpoint not found",
            "path": str(request.url),
            "timestamp": get_timestamp()
        }
    )