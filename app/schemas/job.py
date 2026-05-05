from pydantic import BaseModel


class JobRead(BaseModel):
    id: int
    status: str
    celery_task_id: str | None = None
    result_message: str | None = None
