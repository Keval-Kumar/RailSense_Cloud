"""Security utilities: password hashing, rate limiting, and input sanitization."""
import time
import re
from collections import defaultdict
from fastapi import HTTPException, Request
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Simple in-memory sliding window rate limiter per IP
_request_log: dict[str, list[float]] = defaultdict(list)


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def sanitize_query(text: str, max_len: int = 80) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9\s\-_.]", "", text or "")
    return cleaned.strip()[:max_len]


def check_rate_limit(request: Request, max_requests: int = 120, window_seconds: int = 60) -> None:
    client_ip = request.client.host if request.client else "unknown"
    now = time.time()
    timestamps = [ts for ts in _request_log[client_ip] if now - ts < window_seconds]
    if len(timestamps) >= max_requests:
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded. Please wait before sending more requests.",
        )
    timestamps.append(now)
    _request_log[client_ip] = timestamps
