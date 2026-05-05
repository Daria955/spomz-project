from collections import defaultdict, deque
from statistics import mean
from threading import Lock

_recent = deque(maxlen=5000)
_lock = Lock()


def record_request_metric(path: str, method: str, status_code: int, duration_ms: float, client_ip: str):
    with _lock:
        _recent.append({
            "path": path,
            "method": method,
            "status_code": status_code,
            "duration_ms": round(duration_ms, 2),
            "client_ip": client_ip,
        })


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
        result.append({
            "route": key,
            "requests": len(durations),
            "avg_ms": round(mean(durations), 2),
            "max_ms": round(max(durations), 2),
            "errors": errors[key],
            "hot_score": round(len(durations) * mean(durations), 2),
        })
    result.sort(key=lambda x: (-x["hot_score"], -x["requests"], -x["avg_ms"]))
    return result[:top_n]


def get_recent_metrics(limit: int = 100):
    items = list(_recent)
    return items[-limit:]
