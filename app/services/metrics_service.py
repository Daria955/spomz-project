from collections import defaultdict, deque
from statistics import mean
from threading import Lock


_recent = deque(maxlen=5000)
_lock = Lock()


def record_request_metric(
    path: str,
    method: str,
    status_code: int,
    duration_ms: float,
    client_ip: str,
):
    with _lock:
        _recent.append({
            "path": path,
            "method": method,
            "status_code": status_code,
            "duration_ms": round(duration_ms, 2),
            "client_ip": client_ip,
        })


def _get_heat_level(hot_score: float, errors: int, avg_ms: float) -> str:
    if errors >= 10 or avg_ms >= 1000 or hot_score >= 50000:
        return "high"

    if errors >= 3 or avg_ms >= 400 or hot_score >= 15000:
        return "medium"

    return "low"


def get_hotspots(top_n: int = 10):
    grouped = defaultdict(list)
    errors = defaultdict(int)

    for item in list(_recent):
        key = f"{item['method']} {item['path']}"
        grouped[key].append(item["duration_ms"])

        if item["status_code"] >= 400:
            errors[key] += 1

    result = []

    for key, durations in grouped.items():
        request_count = len(durations)
        avg_ms = round(mean(durations), 2)
        max_ms = round(max(durations), 2)
        error_count = errors[key]

        hot_score = round((request_count * avg_ms) + (error_count * 500), 2)

        result.append({
            "route": key,
            "requests": request_count,
            "avg_ms": avg_ms,
            "max_ms": max_ms,
            "errors": error_count,
            "hot_score": hot_score,
            "level": _get_heat_level(hot_score, error_count, avg_ms),
        })

    result.sort(key=lambda item: (-item["hot_score"], -item["requests"], -item["avg_ms"]))

    return result[:top_n]


def get_recent_metrics(limit: int = 100):
    items = list(_recent)
    return items[-limit:]