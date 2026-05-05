import json
import redis
from app.core.config import settings

r = redis.from_url(settings.REDIS_URL, decode_responses=True)


def set_job_status(task_id: str, payload: dict):
    r.set(f"job:{task_id}", json.dumps(payload, ensure_ascii=False), ex=86400)


def get_job_status(task_id: str):
    data = r.get(f"job:{task_id}")
    return json.loads(data) if data else None
