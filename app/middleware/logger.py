import time
from fastapi import Request
from app.utils.helpers import get_logger

logger = get_logger(__name__)

async def log_requests(request: Request, call_next):
    """
    Logs every request and response.
    Shows method, path, status code and response time.
    """
    start_time = time.time()

    # Log incoming request
    logger.info(f"REQUEST  | {request.method} {request.url.path} | IP: {request.client.host}")

    # Process request
    response = await call_next(request)

    # Calculate response time
    duration = round((time.time() - start_time) * 1000, 2)

    # Log response
    logger.info(
        f"RESPONSE | {request.method} {request.url.path} | "
        f"Status: {response.status_code} | "
        f"Time: {duration}ms"
    )

    # Add response time header
    response.headers["X-Response-Time"] = f"{duration}ms"

    return response