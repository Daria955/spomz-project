from starlette.middleware.base import BaseHTTPMiddleware
from fastapi.responses import JSONResponse
import ipaddress
import re
from urllib.parse import urlparse
from app.core.config import settings


SAFE_METHODS = {"GET", "HEAD", "OPTIONS"}
CSRF_EXEMPT_SUFFIXES = {"/auth/login", "/auth/refresh", "/auth/csrf"}


def _is_csrf_exempt(path: str) -> bool:
    return any(path.endswith(suffix) for suffix in CSRF_EXEMPT_SUFFIXES)


def _is_private_or_local_host(host_without_port: str) -> bool:
    if host_without_port in {"localhost", "127.0.0.1", "0.0.0.0", "10.0.2.2", "host.docker.internal"}:
        return True
    try:
        ip = ipaddress.ip_address(host_without_port)
        return ip.is_private or ip.is_loopback
    except ValueError:
        return False


def _is_allowed_host(host_without_port: str) -> bool:
    if not settings.ALLOWED_HOSTS or "*" in settings.ALLOWED_HOSTS:
        return True
    return host_without_port in settings.ALLOWED_HOSTS or _is_private_or_local_host(host_without_port)


def _is_allowed_origin(origin: str) -> bool:
    # Desktop frameworks иногда отправляют Origin: null / file.
    # Для Bearer JWT это не session-cookie авторизация, поэтому не ломаем локальные клиенты.
    if origin in {"null", "file://", "tauri://localhost", "capacitor://localhost", "ionic://localhost"}:
        return True
    if origin in settings.CSRF_TRUSTED_ORIGINS or "*" in settings.CSRF_TRUSTED_ORIGINS:
        return True
    if settings.CORS_ORIGIN_REGEX and re.match(settings.CORS_ORIGIN_REGEX, origin):
        return True
    parsed = urlparse(origin)
    host = (parsed.hostname or "").lower()
    return _is_private_or_local_host(host)


class RequestGuardMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        path = request.url.path
        host = request.headers.get("host", "")
        host_without_port = host.split(":")[0].lower() if host else ""

        if host_without_port and not _is_allowed_host(host_without_port):
            return JSONResponse(status_code=400, content={"detail": f"Недопустимый Host: {host_without_port}"})

        if settings.ENFORCE_HTTPS:
            forwarded_proto = request.headers.get("x-forwarded-proto")
            if request.url.scheme != "https" and forwarded_proto != "https":
                return JSONResponse(status_code=400, content={"detail": "Требуется HTTPS"})

        docs_like = path in {"/docs", "/redoc", "/favicon.ico"} or path.endswith("/openapi.json")
        csrf_exempt = docs_like or _is_csrf_exempt(path)

        if request.method not in SAFE_METHODS and not csrf_exempt:
            origin = request.headers.get("origin")
            if origin and settings.CSRF_TRUSTED_ORIGINS and "*" not in settings.CSRF_TRUSTED_ORIGINS and not _is_allowed_origin(origin):
                return JSONResponse(status_code=403, content={"detail": "Недопустимый Origin"})

            csrf_cookie = request.cookies.get(settings.CSRF_COOKIE_NAME)
            csrf_header = request.headers.get(settings.CSRF_HEADER_NAME)
            auth_header = request.headers.get("authorization")

            # В проекте авторизация идет через Bearer JWT, а не через session-cookie.
            # Поэтому CSRF проверяем только для небезопасных browser cookie-запросов без Bearer.
            if settings.CSRF_PROTECTION_ENABLED and csrf_cookie and not auth_header:
                if not csrf_header or csrf_cookie != csrf_header:
                    return JSONResponse(status_code=403, content={"detail": "CSRF token missing or invalid"})

        return await call_next(request)
