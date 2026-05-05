from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "SPOMZ API"
    API_V1_PREFIX: str = "/api/v1"
    SECRET_KEY: str = "change-me"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    POSTGRES_SERVER: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = ""
    POSTGRES_DB: str = "spomz"
    REDIS_URL: str = "redis://localhost:6379/0"
    REPORTS_DIR: str = "storage/reports"
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000", "http://127.0.0.1:3000",
        "http://localhost:3001", "http://127.0.0.1:3001",
        "http://localhost:5173", "http://127.0.0.1:5173",
        "http://localhost:5174", "http://127.0.0.1:5174",
        "http://localhost:8080", "http://127.0.0.1:8080",
        "http://localhost:8081", "http://127.0.0.1:8081",
        "http://localhost", "http://127.0.0.1", "http://tauri.localhost",
        "capacitor://localhost", "ionic://localhost",
        "tauri://localhost", "http://localhost:1420", "http://127.0.0.1:1420",
        "http://localhost:1421", "http://127.0.0.1:1421",
    ]
    # Разрешаем локальные клиенты на любых dev-портах и клиенты из локальной сети.
    # Это нужно для desktop/mobile, где origin часто отличается от браузерного веба.
    CORS_ORIGIN_REGEX: str | None = (
        r"^https?://("
        r"localhost|127\.0\.0\.1|10\.0\.2\.2|"
        r"10\.\d{1,3}\.\d{1,3}\.\d{1,3}|"
        r"172\.(1[6-9]|2\d|3[0-1])\.\d{1,3}\.\d{1,3}|"
        r"192\.168\.\d{1,3}\.\d{1,3}"
        r")(:\d+)?$"
    )
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_REQUESTS_PER_MINUTE: int = 120
    RATE_LIMIT_LOGIN_PER_MINUTE: int = 8
    MAX_UPLOAD_SIZE_MB: int = 10
    ALLOWED_REPORT_EXTENSIONS: List[str] = [".doc", ".docx", ".pdf"]
    SECURE_HEADERS_ENABLED: bool = True
    ALLOWED_HOSTS: List[str] = ["localhost", "127.0.0.1", "0.0.0.0", "api", "10.0.2.2", "host.docker.internal"]
    CSRF_TRUSTED_ORIGINS: List[str] = [
        "http://localhost:3000", "http://127.0.0.1:3000",
        "http://localhost:3001", "http://127.0.0.1:3001",
        "http://localhost:5173", "http://127.0.0.1:5173",
        "http://localhost:5174", "http://127.0.0.1:5174",
        "http://localhost:8080", "http://127.0.0.1:8080",
        "http://localhost:8081", "http://127.0.0.1:8081",
        "http://localhost", "http://127.0.0.1", "http://tauri.localhost",
        "capacitor://localhost", "ionic://localhost", "tauri://localhost",
        "http://localhost:1420", "http://127.0.0.1:1420",
        "http://localhost:1421", "http://127.0.0.1:1421",
    ]
    CSRF_PROTECTION_ENABLED: bool = True
    CSRF_COOKIE_NAME: str = "csrf_token"
    CSRF_HEADER_NAME: str = "X-CSRF-Token"
    ENFORCE_HTTPS: bool = False
    HSTS_ENABLED: bool = False
    ENABLE_DOCS_IN_DEV: bool = True

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=True, extra="ignore")

    @property
    def SQLALCHEMY_DATABASE_URI(self) -> str:
        password_part = f":{self.POSTGRES_PASSWORD}" if self.POSTGRES_PASSWORD else ""
        return (
            f"postgresql+psycopg2://{self.POSTGRES_USER}{password_part}@"
            f"{self.POSTGRES_SERVER}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )


settings = Settings()
