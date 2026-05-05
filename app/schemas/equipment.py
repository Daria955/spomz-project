from datetime import date
from pydantic import BaseModel, Field, ConfigDict, field_validator
from app.schemas.common import ORMModel


class EquipmentCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    number: str = Field(min_length=1, max_length=50)
    model: str = Field(min_length=1, max_length=100)
    commissioning_date: date | None = None
    equipment_type: str = Field(default="furnace", min_length=2, max_length=50)
    responsible_master_id: int = Field(gt=0)

    @field_validator("number", "model", "equipment_type")
    @classmethod
    def strip_values(cls, value: str) -> str:
        return value.strip()


class EquipmentRead(ORMModel):
    id: int
    number: str
    model: str
    status: str
    equipment_type: str
