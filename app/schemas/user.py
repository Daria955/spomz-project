from pydantic import BaseModel, Field, ConfigDict, field_validator
from app.schemas.common import ORMModel


def _normalize_project_email(value: str) -> str:
    value = value.strip().lower()
    if "@" not in value or value.startswith("@") or value.endswith("@"):
        raise ValueError("Введите email в формате name@example.com")
    local, domain = value.rsplit("@", 1)
    if not local or not domain or "." not in domain:
        raise ValueError("Введите email в формате name@example.com")
    return value


class UserCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    full_name: str = Field(min_length=3, max_length=200)
    phone: str | None = Field(default=None, min_length=6, max_length=20)
    # Не используем EmailStr: демо-логины проекта имеют домен .local,
    # а email-validator считает .local служебным доменом и ломает /users/me.
    email: str = Field(min_length=3, max_length=200)
    role_name: str = Field(min_length=3, max_length=50)
    access_code: str = Field(min_length=4, max_length=128)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        return _normalize_project_email(value)

    @field_validator("role_name")
    @classmethod
    def validate_role(cls, value: str) -> str:
        allowed = {"admin", "master", "worker"}
        if value not in allowed:
            raise ValueError(f"role_name must be one of: {', '.join(sorted(allowed))}")
        return value


class UserRead(ORMModel):
    id: int
    full_name: str
    phone: str | None = None
    email: str
    master_status: str | None = None
