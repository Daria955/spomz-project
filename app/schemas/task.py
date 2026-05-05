from pydantic import BaseModel, Field, ConfigDict
from app.schemas.common import ORMModel


class TaskAssign(BaseModel):
    model_config = ConfigDict(extra="forbid")

    request_id: int = Field(gt=0)
    master_id: int = Field(gt=0)
    comment: str | None = Field(default=None, max_length=2000)


class TaskStart(BaseModel):
    model_config = ConfigDict(extra="forbid")

    task_id: int = Field(gt=0)


class TaskRead(ORMModel):
    id: int
    request_id: int | None = None
    master_id: int
    status: str
    comment: str | None = None
    title: str
