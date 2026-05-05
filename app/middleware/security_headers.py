from starlette.middleware.base import BaseHTTPMiddleware
from app.core.config import settings


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        response = await call_next(request)
        if not settings.SECURE_HEADERS_ENABLED:
            return response

        path = request.url.path
        docs_like = path in {"/docs", "/redoc"} or path.endswith("/openapi.json")

        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["X-XSS-Protection"] = "0"
        response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=(), payment=(), usb=()"
        response.headers["Cache-Control"] = "no-store"

        # Не ломаем Swagger UI: ему нужны inline script/style.
        if docs_like:
            response.headers["Content-Security-Policy"] = (
                "default-src 'self' https: data: blob:; "
                "img-src 'self' https: data: blob:; "
                "style-src 'self' 'unsafe-inline' https:; "
                "script-src 'self' 'unsafe-inline' 'unsafe-eval' https:; "
                "font-src 'self' https: data:; "
                "connect-src 'self' https: http:; "
                "frame-ancestors 'none'; base-uri 'self'; form-action 'self'"
            )
            # Для docs не ставим слишком строгие cross-origin policy headers.
            # response.headers — это MutableHeaders, у него нет метода pop() в Starlette.
            # Используем безопасное удаление, чтобы Swagger не падал с 500.
            if "Cross-Origin-Opener-Policy" in response.headers:
                del response.headers["Cross-Origin-Opener-Policy"]
            if "Cross-Origin-Resource-Policy" in response.headers:
                del response.headers["Cross-Origin-Resource-Policy"]
        else:
            response.headers["Content-Security-Policy"] = (
                "default-src 'self'; object-src 'none'; frame-ancestors 'none'; "
                "base-uri 'self'; form-action 'self'"
            )
            response.headers["Cross-Origin-Opener-Policy"] = "same-origin"
            response.headers["Cross-Origin-Resource-Policy"] = "same-origin"

        if settings.HSTS_ENABLED:
            response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        return response
