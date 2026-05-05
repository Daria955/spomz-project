import time
import redis
from fastapi import HTTPException, Request
from app.core.config import settings

try:
    redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)
except Exception:
    redis_client = None

_fallback_store: dict[str, tuple[int, float]] = {}


def _increment_local(key: str, window_seconds: int) -> int:
    now = time.time()
    count, expires_at = _fallback_store.get(key, (0, now + window_seconds))
    if now > expires_at:
        count, expires_at = 0, now + window_seconds
    count += 1
    _fallback_store[key] = (count, expires_at)
    return count


def check_rate_limit(request: Request, bucket: str, limit: int, window_seconds: int = 60):
    if not settings.RATE_LIMIT_ENABLED:
        return
    client_ip = request.client.host if request.client else "unknown"
    key = f"ratelimit:{bucket}:{client_ip}"
    current = None
    if redis_client:
        try:
            current = redis_client.incr(key)
            if current == 1:
                redis_client.expire(key, window_seconds)
        except Exception:
            current = None
    if current is None:
        current = _increment_local(key, window_seconds)
    if current > limit:
        raise HTTPException(status_code=429, detail="Слишком много запросов. Попробуйте позже.")
