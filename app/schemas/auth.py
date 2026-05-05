from pydantic import BaseModel, Field, ConfigDict, field_validator


class LoginByAccessCode(BaseModel):
    model_config = ConfigDict(extra="forbid")

    # Для входа используем email как логин.
    # Не используем EmailStr здесь, потому что демо-аккаунты имеют домен .local,
    # а email-validator считает .local зарезервированным доменом.
    email: str = Field(min_length=3, max_length=200)
    access_code: str = Field(min_length=4, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_login_email(cls, value: str) -> str:
        value = value.strip().lower()
        if "@" not in value or value.startswith("@") or value.endswith("@"):
            raise ValueError("Введите email в формате name@example.com")
        return value


class RefreshTokenRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    refresh_token: str = Field(min_length=10)


class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
