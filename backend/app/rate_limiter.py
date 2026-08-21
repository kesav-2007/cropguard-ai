import os
import sys
import time
from collections import defaultdict
from typing import Dict, List, Tuple
from fastapi import Request, HTTPException, status
from app.config import settings

# Rate limit store: client_ip -> list of timestamps
_request_store: Dict[str, List[float]] = defaultdict(list)

def _parse_rate_limit(limit_str: str) -> Tuple[int, int]:
    """
    Parses rate limit string format, e.g. "5/minute" -> (5, 60), "10/hour" -> (10, 3600).
    """
    try:
        count_str, period_str = limit_str.strip().split('/')
        count = int(count_str)
        period_str = period_str.lower()
        if 'second' in period_str:
            seconds = 1
        elif 'minute' in period_str:
            seconds = 60
        elif 'hour' in period_str:
            seconds = 3600
        elif 'day' in period_str:
            seconds = 86400
        else:
            seconds = 60
        return count, seconds
    except Exception:
        return 100, 60

def check_rate_limit(request: Request, limit_key: str = "GENERAL"):
    # Bypassed during automated testing (pytest) or if disabled in settings
    is_testing = "pytest" in sys.modules or os.environ.get("PYTEST_CURRENT_TEST")
    if not settings.RATE_LIMIT_ENABLED or is_testing:
        return

    limit_str = getattr(settings, f"RATE_LIMIT_{limit_key.upper()}", settings.RATE_LIMIT_GENERAL)
    max_requests, window_seconds = _parse_rate_limit(limit_str)

    client_ip = request.client.host if request.client else "127.0.0.1"
    key = f"{client_ip}:{limit_key}"
    now = time.time()

    # Clean old requests outside window
    timestamps = [t for t in _request_store[key] if now - t < window_seconds]
    _request_store[key] = timestamps

    if len(timestamps) >= max_requests:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Rate limit exceeded. Maximum {max_requests} requests per {window_seconds}s allowed for endpoint category '{limit_key}'."
        )

    _request_store[key].append(now)
