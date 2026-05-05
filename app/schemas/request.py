from pydantic import BaseModel, Field, ConfigDict
from app.schemas.common import ORMModel


class RequestCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    equipment_id: int = Field(gt=0)
    description: str = Field(min_length=5, max_length=2000)


class RequestRead(ORMModel):
    id: int
    equipment_id: int
    description: str
    status: str
