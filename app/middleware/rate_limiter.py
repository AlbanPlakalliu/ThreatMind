import time
from collections import defaultdict
from fastapi import Request
from fastapi.responses import JSONResponse
from app.utils.helpers import get_logger, get_timestamp

logger = get_logger(__name__)

# Store request counts per IP
request_counts = defaultdict(list)

# Limits
MAX_REQUESTS = 60      # Max requests
TIME_WINDOW = 60       # Per 60 seconds

async def rate_limit(request: Request, call_next):
    """
    Rate limiter — max 60 requests per minute per IP.
    Protects the API from abuse and overload.
    """
    client_ip = request.client.host
    now = time.time()

    # Clean old requests outside time window
    request_counts[client_ip] = [
        t for t in request_counts[client_ip]
        if now - t < TIME_WINDOW
    ]

    # Check if limit exceeded
    if len(request_counts[client_ip]) >= MAX_REQUESTS:
        logger.warning(f"Rate limit exceeded for IP: {client_ip}")
        return JSONResponse(
            status_code=429,
            content={
                "status": "error",
                "message": "Too many requests — please wait 60 seconds",
                "limit": MAX_REQUESTS,
                "window_seconds": TIME_WINDOW,
                "timestamp": get_timestamp()
            }
        )

    # Register this request
    request_counts[client_ip].append(now)

    return await call_next(request)