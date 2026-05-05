import time
from starlette.middleware.base import BaseHTTPMiddleware
from app.services.metrics_service import record_request_metric


class RequestMetricsMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        started = time.perf_counter()
        response = await call_next(request)
        duration_ms = (time.perf_counter() - started) * 1000
        client_ip = request.client.host if request.client else "unknown"
        record_request_metric(request.url.path, request.method, response.status_code, duration_ms, client_ip)
        response.headers["X-Process-Time-Ms"] = f"{duration_ms:.2f}"
        return response
